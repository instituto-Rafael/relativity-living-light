"""Black-box tests for local, append-only operational receipts."""

import json
import hashlib
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).resolve().parents[1] / "tools" / "rll_attempt_syslog.py"


class AttemptSyslogTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.log = self.root / "log"

    def run_cli(self, *args, code=0):
        result = subprocess.run([sys.executable, "-I", str(TOOL), *map(str, args)],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, code, result.stderr or result.stdout)
        return result

    def draft(self, event_id="S1", state="NOT_RUN", extra=()):
        result = self.run_cli("draft", "--log-dir", self.log, "--event-id", event_id,
                              "--source-ref", "GitHub:rll/lab@8bc07e2d", "--authority", "RLL",
                              "--route", "AGENTS->START_HERE->RLL", "--action", "inspect",
                              "--state", state, "--gap-kind", "NOT_RUN", "--gap-detail", "device",
                              "--rollback", "append a superseding event", "--next-action", "run gate",
                              "--utc", "2027-01-02T12:00:00Z", *extra)
        path = self.root / (event_id + ".json")
        path.write_text(result.stdout, encoding="utf-8")
        return path

    def append(self, path, code=0):
        return self.run_cli("append", "--log-dir", self.log, "--draft", path, code=code)

    def test_draft_is_read_only_and_append_has_readback(self):
        first = self.draft()
        self.assertFalse(self.log.exists())
        receipt = json.loads(self.append(first).stdout)
        self.assertEqual(receipt["sequence"], 1)
        self.assertEqual(receipt["readback"], "PASS_SCOPED_LOCAL")
        original = (self.log / "000001.json").read_bytes()
        self.assertEqual(receipt["receipt_byte_sha256"], hashlib.sha256(original).hexdigest())
        second = self.draft("S2", "FAIL", ("--supersedes", "S1"))
        self.append(second)
        self.assertEqual((self.log / "000001.json").read_bytes(), original)
        checked = json.loads(self.run_cli("verify", "--log-dir", self.log).stdout)
        self.assertEqual(checked["count"], 2)
        self.assertEqual(checked["last_id"], "S2")
        self.assertFalse(checked["claim_allowed"])

    def test_stale_draft_and_duplicate_do_not_replace_history(self):
        first, stale = self.draft("S1"), self.draft("S2")
        self.append(first)
        prior = (self.log / "000001.json").read_bytes()
        self.append(stale, code=2)
        self.assertFalse((self.log / "000002.json").exists())
        self.append(first, code=2)
        self.assertEqual((self.log / "000001.json").read_bytes(), prior)

    def test_hash_tamper_is_detected_and_blocks_successor(self):
        self.append(self.draft())
        first = self.log / "000001.json"
        first.write_bytes(first.read_bytes().replace(b'"action":"inspect"', b'"action":"tampered"'))
        self.run_cli("verify", "--log-dir", self.log, code=2)
        self.run_cli("draft", "--log-dir", self.log, "--event-id", "S2",
                     "--source-ref", "ref", "--authority", "RLL", "--route", "route",
                     "--action", "next", "--state", "NOT_RUN", "--gap-kind", "UNKNOWN",
                     "--gap-detail", "missing", "--rollback", "successor", "--next-action", "reconcile", code=2)

    def test_false_pass_and_unknown_state_are_rejected(self):
        self.run_cli("draft", "--log-dir", self.log, "--event-id", "S1",
                     "--source-ref", "ref", "--authority", "RLL", "--route", "route",
                     "--action", "claim", "--state", "PASS_SCOPED", "--gap-kind", "NONE",
                     "--rollback", "successor", "--next-action", "review", code=2)
        self.run_cli("draft", "--log-dir", self.log, "--event-id", "S1",
                     "--source-ref", "ref", "--authority", "RLL", "--route", "route",
                     "--action", "claim", "--state", "PASS_GLOBAL", "--gap-kind", "NONE",
                     "--rollback", "successor", "--next-action", "review", code=2)
        self.assertFalse(self.log.exists())

    def test_missing_entry_and_symlink_are_rejected(self):
        self.append(self.draft())
        (self.log / "000002.json").symlink_to(self.root / "S1.json")
        self.run_cli("verify", "--log-dir", self.log, code=2)

    def test_concurrent_drafts_cannot_both_claim_same_predecessor(self):
        first, second = self.draft("S1"), self.draft("S2")
        processes = [subprocess.Popen([sys.executable, "-I", str(TOOL), "append",
                                       "--log-dir", str(self.log), "--draft", str(path)],
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                     for path in (first, second)]
        codes = [p.communicate(timeout=10) or p.returncode for p in processes]
        self.assertEqual(sorted(p.returncode for p in processes), [0, 2], codes)
        self.assertEqual(json.loads(self.run_cli("verify", "--log-dir", self.log).stdout)["count"], 1)

    def test_modified_claim_gate_rejected_even_with_recomputed_hash(self):
        first = self.draft()
        record = json.loads(first.read_text(encoding="utf-8"))
        record["claim_allowed"] = True
        first.write_text(json.dumps(record), encoding="utf-8")
        self.append(first, code=2)
        self.assertEqual(json.loads(self.run_cli("verify", "--log-dir", self.log).stdout)["count"], 0)


if __name__ == "__main__":
    unittest.main()
