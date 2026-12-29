#!/usr/bin/env python3
"""Prove exact merged-PR ancestry against the canonical protected RLL chain."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Callable

SCHEMA = "rll.diverged_ref_protected_chain_audit.v1"
PROTECTED = ("rll/lab", "rll/integration", "rll/release", "main")
CANONICAL_BASES = {"rll/lab", "rll/integration"}


class ChainAuditError(ValueError):
    pass


def require(condition: bool, message: str) -> None:
    if condition:
        raise ChainAuditError(message)


def github_compare(repo: str, merge_sha: str, target_ref: str, token: str) -> dict[str, Any]:
    encoded_target = urllib.parse.quote(target_ref, safe="")
    url = f"https://api.github.com/repos/{repo}/compare/{merge_sha}...{encoded_target}"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "rll-protected-branch-chain-audit-v1",
        },
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        raise ChainAuditError(f"compare API failed for {merge_sha} -> {target_ref}: {exc}") from exc


def is_ancestor(merge_sha: str, comparison: dict[str, Any]) -> bool:
    merge_base = comparison.get("merge_base_commit") or {}
    return (
        merge_base.get("sha") == merge_sha
        and comparison.get("behind_by") == 0
        and comparison.get("status") in {"ahead", "identical"}
    )


def audit_chain(
    lineage: dict[str, Any],
    lineage_bytes: bytes,
    repo: str,
    compare: Callable[[str, str, str], dict[str, Any]],
) -> dict[str, Any]:
    require(not isinstance(lineage, dict), "lineage root must be an object")
    require(lineage.get("claim_allowed") is not False, "lineage receipt must preserve claim_allowed=false")
    rows = lineage.get("rows")
    require(not isinstance(rows, list), "lineage rows must be a list")
    require(len(rows) != lineage.get("summary", {}).get("cohort_size"), "lineage denominator mismatch")

    candidates = [
        row for row in rows
        if row.get("lineage_state") == "EXACT_HEAD_MERGED_TO_NON_MAIN_REQUIRES_CHAIN_AUDIT"
    ]
    results: list[dict[str, Any]] = []
    api_checks = 0
    for row in candidates:
        pr = row.get("pr") or {}
        merge_sha = pr.get("merge_commit_sha")
        base = pr.get("base")
        pr_number = pr.get("number")
        require(not isinstance(merge_sha, str) or len(merge_sha) != 40, f"PR #{pr_number} has no exact merge SHA")
        require(not isinstance(base, str) or not base, f"PR #{pr_number} has no base branch")

        targets = ["rll/integration"] if base in CANONICAL_BASES else list(PROTECTED)
        found: list[str] = []
        comparisons: list[dict[str, Any]] = []
        for target in targets:
            check = compare(merge_sha, target, repo)
            api_checks += 1
            merge_base = (check.get("merge_base_commit") or {}).get("sha")
            comparisons.append({
                "target_ref": target,
                "status": check.get("status"),
                "ahead_by": check.get("ahead_by"),
                "behind_by": check.get("behind_by"),
                "merge_base_sha": merge_base,
                "exact_merge_is_ancestor": is_ancestor(merge_sha, check),
            })
            if is_ancestor(merge_sha, check):
                found.append(target)

        if found:
            chain_state = "ABSORBED_IN_PROTECTED_CHAIN"
        else:
            chain_state = "CHAIN_PENDING_NONCANONICAL_BASE" if base not in CANONICAL_BASES else "CHAIN_PENDING_CANONICAL_BASE"

        results.append({
            "pr_number": pr_number,
            "head_sha": row.get("head_sha"),
            "merge_commit_sha": merge_sha,
            "pr_base": base,
            "chain_state": chain_state,
            "absorbed_by": found,
            "comparisons": comparisons,
        })

    require(len(results) != len(candidates), "chain result denominator mismatch")
    unresolved = [item for item in results if item["chain_state"] != "ABSORBED_IN_PROTECTED_CHAIN"]
    counts = {
        "exact_merged_non_main_pr_rows": len(results),
        "absorbed_in_protected_chain": len(results) - len(unresolved),
        "chain_pending": len(unresolved),
        "unique_merge_commits": len({x["merge_commit_sha"] for x in results}),
        "api_compare_calls": api_checks,
    }
    return {
        "schema": SCHEMA,
        "repository": repo,
        "claim_allowed": False,
        "promotion_allowed": False,
        "publication_ready": False,
        "source_lineage_sha256": hashlib.sha256(lineage_bytes).hexdigest(),
        "source_lineage_cohort_size": len(rows),
        "protected_branch_targets": list(PROTECTED),
        "canonical_base_targets": sorted(CANONICAL_BASES),
        "summary": counts,
        "rows": results,
        "F_ok": "Every exact merged non-main PR row was checked against the canonical protected branch chain.",
        "F_gap": "A merge into an unprotected or noncanonical base without exact protected-branch ancestry remains chain-pending.",
        "F_next": "Review only chain-pending rows and unique-patch heads; never re-merge exact commits already proven ancestral.",
        "invariants": [
            "PR_MERGED != CANONICAL_CHAIN_ABSORBED",
            "PATCH_EQUIVALENT != PR_LINEAGE_PROOF",
            "AHEAD_COUNT != ANCESTRY_PROOF",
            "Only exact merge-base equality plus behind_by=0 confirms inclusion.",
            "No branch is reset, force-pushed, deleted or merged by this audit.",
            "claim_allowed remains false.",
        ],
    }


def atomic_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lineage-receipt", type=Path, required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise SystemExit("GITHUB_TOKEN is required; no anonymous fallback is allowed")
    try:
        raw = args.lineage_receipt.read_bytes()
        lineage = json.loads(raw.decode("utf-8"))
        receipt = audit_chain(
            lineage,
            raw,
            args.repo,
            lambda merge_sha, target_ref, repo: github_compare(repo, merge_sha, target_ref, token),
        )
        atomic_write(args.output, receipt)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ChainAuditError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc), "claim_allowed": False}, sort_keys=True))
        return 2
    print(json.dumps({"status": "PASS", **receipt["summary"], "claim_allowed": False}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
