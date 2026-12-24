from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / "tools" / "audit_diverged_ref_protected_chain_v1.py"
SPEC = importlib.util.spec_from_file_location("protected_chain", PATH)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def comparison(merge_sha: str, status: str = "ahead", behind: int = 0) -> dict:
    return {
        "status": status,
        "ahead_by": 10 if status == "ahead" else 0,
        "behind_by": behind,
        "merge_base_commit": {"sha": merge_sha if behind == 0 else "f" * 40},
    }


def lineage() -> dict:
    return {
        "claim_allowed": False,
        "summary": {"cohort_size": 3},
        "rows": [
            {
                "lineage_state": "EXACT_HEAD_MERGED_TO_NON_MAIN_REQUIRES_CHAIN_AUDIT",
                "head_sha": "a" * 40,
                "pr": {"number": 1, "base": "rll/lab", "merge_commit_sha": "1" * 40},
            },
            {
                "lineage_state": "EXACT_HEAD_MERGED_TO_NON_MAIN_REQUIRES_CHAIN_AUDIT",
                "head_sha": "b" * 40,
                "pr": {"number": 2, "base": "rll/integration", "merge_commit_sha": "2" * 40},
            },
            {
                "lineage_state": "EXACT_HEAD_MERGED_TO_NON_MAIN_REQUIRES_CHAIN_AUDIT",
                "head_sha": "c" * 40,
                "pr": {"number": 3, "base": "temporary/agent-branch", "merge_commit_sha": "3" * 40},
            },
        ],
    }


class ProtectedBranchChainAuditTests(unittest.TestCase):
    def test_lab_and_integration_base_merges_are_checked_against_integration(self):
        seen = []
        def compare(merge, target, repo):
            seen.append((merge, target, repo))
            return comparison(merge, "diverged", behind=2) if merge == "3" * 40 else comparison(merge, "identical" if merge == "2" * 40 else "ahead")
        result = MODULE.audit_chain(lineage(), b"{}", "owner/repo", compare)
        self.assertEqual(result["summary"]["exact_merged_non_main_pr_rows"], 3)
        self.assertEqual(result["summary"]["absorbed_in_protected_chain"], 2)
        self.assertEqual(result["summary"]["chain_pending"], 1)
        self.assertEqual(len(seen), 6)
        self.assertEqual(seen[0][1], "rll/integration")
        self.assertEqual(seen[1][1], "rll/integration")
        self.assertFalse(result["claim_allowed"])
        self.assertFalse(result["promotion_allowed"])

    def test_noncanonical_base_checks_all_protected_targets(self):
        seen = []
        def compare(merge, target, repo):
            seen.append(target)
            return comparison(merge, "diverged", behind=2)
        result = MODULE.audit_chain(lineage(), b"lineage", "owner/repo", compare)
        self.assertEqual(
            seen[-4:],
            ["rll/lab", "rll/integration", "rll/release", "main"],
        )
        pending = next(row for row in result["rows"] if row["pr_number"] == 3)
        self.assertEqual(pending["chain_state"], "CHAIN_PENDING_NONCANONICAL_BASE")

    def test_missing_or_invalid_merge_sha_fails_closed(self):
        data = lineage()
        data["rows"][0]["pr"]["merge_commit_sha"] = "not-a-sha"
        with self.assertRaises(MODULE.ChainAuditError):
            MODULE.audit_chain(data, b"{}", "owner/repo", lambda *_: comparison("1" * 40))

    def test_lineage_denominator_mismatch_fails_closed(self):
        data = lineage()
        data["summary"]["cohort_size"] = 4
        with self.assertRaises(MODULE.ChainAuditError):
            MODULE.audit_chain(data, b"{}", "owner/repo", lambda *_: comparison("1" * 40))

    def test_claim_promotion_in_lineage_blocks_chain_audit(self):
        data = lineage()
        data["claim_allowed"] = True
        with self.assertRaises(MODULE.ChainAuditError):
            MODULE.audit_chain(data, b"{}", "owner/repo", lambda *_: comparison("1" * 40))


if __name__ == "__main__":
    unittest.main()
