#!/usr/bin/env python3
"""Draft, append and verify local RLL operational attempt receipts.

Each final record is an immutable numbered file. The SHA-256 chain covers the
receipt metadata, not the bytes or truth of any external source it references.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import uuid

SCHEMA = "rll.attempt_syslog.v1"
STATES = {"PROPOSED", "NOT_RUN", "BLOCKED", "IMPLEMENTED_UNTESTED", "PASS_SCOPED", "FAIL"}
GAPS = {"NONE", "UNKNOWN", "ABSENT", "EMPTY", "FALSE", "NOT_RUN", "FAILED"}
MAX_BYTES = 65536
ENTRY = re.compile(r"[0-9]{6}\.json\Z")
EVENT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\Z")


class SyslogError(ValueError):
    pass


def canonical(value: dict) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def digest(record: dict) -> str:
    return hashlib.sha256(canonical({k: v for k, v in record.items() if k != "event_hash"})).hexdigest()


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise SyslogError("duplicate JSON key: " + key)
        result[key] = value
    return result


def parse(raw: bytes) -> dict:
    if len(raw) > MAX_BYTES:
        raise SyslogError("record exceeds 64 KiB")
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SyslogError("invalid UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise SyslogError("record must be a JSON object")
    return value


def validate(record: dict) -> None:
    keys = {"schema", "event_id", "utc", "source_ref", "authority", "route", "action",
            "state", "gap", "evidence_refs", "rollback", "next_action", "supersedes",
            "predecessor_id", "predecessor_hash", "event_hash", "claim_allowed"}
    if set(record) != keys or record["schema"] != SCHEMA or record["claim_allowed"] is not False:
        raise SyslogError("schema, fields or claim boundary invalid")
    if not isinstance(record["event_id"], str) or not EVENT_ID.fullmatch(record["event_id"]):
        raise SyslogError("unsafe event_id")
    for field in ("source_ref", "authority", "route", "action", "rollback", "next_action"):
        if not isinstance(record[field], str) or not record[field].strip():
            raise SyslogError("missing " + field)
    if not isinstance(record["state"], str) or record["state"] not in STATES:
        raise SyslogError("invalid state")
    gap = record["gap"]
    if (not isinstance(gap, dict) or set(gap) != {"kind", "detail"}
            or not isinstance(gap["kind"], str) or gap["kind"] not in GAPS):
        raise SyslogError("invalid typed gap")
    if not isinstance(gap["detail"], str) or (gap["kind"] != "NONE" and not gap["detail"].strip()):
        raise SyslogError("gap requires a detail")
    refs = record["evidence_refs"]
    if not isinstance(refs, list) or any(not isinstance(ref, str) or not ref.strip() for ref in refs):
        raise SyslogError("invalid evidence refs")
    if record["state"] == "PASS_SCOPED" and not refs:
        raise SyslogError("PASS_SCOPED requires an evidence locator")
    if record["supersedes"] is not None and (not isinstance(record["supersedes"], str) or not record["supersedes"].strip()):
        raise SyslogError("invalid supersedes")
    for field in ("predecessor_id", "predecessor_hash"):
        if record[field] is not None and (not isinstance(record[field], str) or not record[field]):
            raise SyslogError("invalid " + field)
    if (record["predecessor_id"] is None) != (record["predecessor_hash"] is None):
        raise SyslogError("predecessor pair incomplete")
    try:
        date = datetime.fromisoformat(record["utc"].replace("Z", "+00:00"))
    except (ValueError, AttributeError) as exc:
        raise SyslogError("invalid UTC timestamp") from exc
    if date.tzinfo is None or date.utcoffset().total_seconds() != 0:
        raise SyslogError("timestamp must be UTC")
    if not isinstance(record["event_hash"], str) or record["event_hash"] != digest(record):
        raise SyslogError("event metadata hash mismatch")


def scan(directory: Path) -> list[dict]:
    if not directory.exists():
        return []
    if directory.is_symlink() or not directory.is_dir():
        raise SyslogError("log path must be a real directory")
    entries = sorted(p for p in directory.iterdir() if p.name != ".write.lock")
    records = []
    seen = set()
    for number, path in enumerate(entries, 1):
        if not ENTRY.fullmatch(path.name) or path.name != f"{number:06d}.json" or path.is_symlink() or not path.is_file():
            raise SyslogError("unexpected, missing or unsafe log entry: " + path.name)
        record = parse(path.read_bytes())
        validate(record)
        if record["event_id"] in seen:
            raise SyslogError("duplicate event_id")
        seen.add(record["event_id"])
        previous = records[-1] if records else None
        if (record["predecessor_id"], record["predecessor_hash"]) != (
            previous["event_id"] if previous else None, previous["event_hash"] if previous else None
        ):
            raise SyslogError("broken predecessor chain at " + path.name)
        records.append(record)
    return records


def make_draft(args) -> dict:
    records = scan(args.log_dir)
    previous = records[-1] if records else None
    record = {
        "schema": SCHEMA, "event_id": args.event_id,
        "utc": args.utc or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "source_ref": args.source_ref, "authority": args.authority, "route": args.route,
        "action": args.action, "state": args.state,
        "gap": {"kind": args.gap_kind, "detail": args.gap_detail},
        "evidence_refs": args.evidence_ref, "rollback": args.rollback,
        "next_action": args.next_action, "supersedes": args.supersedes,
        "predecessor_id": previous["event_id"] if previous else None,
        "predecessor_hash": previous["event_hash"] if previous else None,
        "claim_allowed": False,
    }
    record["event_hash"] = digest(record)
    validate(record)
    if any(old["event_id"] == record["event_id"] for old in records):
        raise SyslogError("duplicate event_id")
    return record


def append(directory: Path, draft_path: Path) -> dict:
    record = parse(draft_path.read_bytes())
    validate(record)
    directory.mkdir(parents=True, exist_ok=True)
    if directory.is_symlink():
        raise SyslogError("log directory symlink")
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_NOFOLLOW", 0)
    lock_fd = os.open(directory / ".write.lock", flags, 0o600)
    try:
        fcntl.flock(lock_fd, fcntl.LOCK_EX)
        records = scan(directory)
        previous = records[-1] if records else None
        if (record["predecessor_id"], record["predecessor_hash"]) != (
            previous["event_id"] if previous else None, previous["event_hash"] if previous else None
        ):
            raise SyslogError("stale draft: predecessor moved; draft a successor")
        if any(old["event_id"] == record["event_id"] for old in records):
            raise SyslogError("duplicate event_id")
        target = directory / f"{len(records) + 1:06d}.json"
        staged = directory / (".pending-" + uuid.uuid4().hex)
        payload = canonical(record)
        if len(payload) > MAX_BYTES:
            raise SyslogError("record exceeds 64 KiB")
        fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0), 0o600)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            os.link(staged, target)
            staged.unlink()
            dir_fd = os.open(directory, os.O_RDONLY)
            try:
                os.fsync(dir_fd)
            finally:
                os.close(dir_fd)
        finally:
            if staged.exists():
                staged.unlink()  # only the unpublished staging file
        if target.read_bytes() != payload or len(scan(directory)) != len(records) + 1:
            raise SyslogError("readback failed; retain file for investigation")
        return {"file": str(target), "sequence": len(records) + 1,
                "event_id": record["event_id"], "metadata_sha256": record["event_hash"],
                "receipt_byte_sha256": hashlib.sha256(payload).hexdigest(),
                "readback": "PASS_SCOPED_LOCAL", "claim_allowed": False}
    finally:
        fcntl.flock(lock_fd, fcntl.LOCK_UN)
        os.close(lock_fd)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    draft = sub.add_parser("draft", help="print a reviewable JSON draft without writing")
    draft.add_argument("--log-dir", type=Path, required=True)
    for name in ("event-id", "source-ref", "authority", "route", "action", "rollback", "next-action"):
        draft.add_argument("--" + name, required=True)
    draft.add_argument("--state", choices=sorted(STATES), required=True)
    draft.add_argument("--gap-kind", choices=sorted(GAPS), required=True)
    draft.add_argument("--gap-detail", default="")
    draft.add_argument("--evidence-ref", action="append", default=[])
    draft.add_argument("--supersedes")
    draft.add_argument("--utc", help="explicit ISO 8601 UTC timestamp; default actual clock")
    write = sub.add_parser("append", help="atomically publish one reviewed draft on local disk")
    write.add_argument("--log-dir", type=Path, required=True)
    write.add_argument("--draft", type=Path, required=True)
    check = sub.add_parser("verify", help="verify every local event and its predecessor")
    check.add_argument("--log-dir", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == "draft":
            print(json.dumps(make_draft(args), ensure_ascii=False, indent=2, sort_keys=True))
        elif args.command == "append":
            print(json.dumps(append(args.log_dir, args.draft), sort_keys=True))
        else:
            records = scan(args.log_dir)
            print(json.dumps({"count": len(records), "last_id": records[-1]["event_id"] if records else None,
                              "last_hash": records[-1]["event_hash"] if records else None,
                              "claim_allowed": False}, sort_keys=True))
    except (SyslogError, OSError) as exc:
        print("RLL_SYSLOG_ERROR: " + str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
