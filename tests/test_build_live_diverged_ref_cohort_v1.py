from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "build_live_diverged_ref_cohort_v1.py"
SPEC = importlib.util.spec_from_file_location("live_cohort", SCRIPT)
assert SPEC and SPEC.loader
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def census() -> dict:
    return {
        "schema": "rll.all_git_refs_topology_census.v1",
        "claim_allowed": False,
        "publication_ready": False,
        "anonymous_remainder": 0,
        "topology_classified_count": 4,
        "current_observed_ref_count": 4,
        "candidate_transition": "REDUCED_CURRENT_REF_TOPOLOGY_COMPLETE",
        "baseline": {"ref": "refs/remotes/origin/main", "commit_sha": "a" * 40},
        "refs": [
            {
                "ref": "refs/remotes/origin/main",
                "name": "main",
                "kind": "remote_branch",
                "commit_sha": "a" * 40,
                "class": "IDENTICAL_TO_BASELINE",
                "ahead": 0,
                "behind": 0,
                "semantic_review_required": False,
            },
            {
                "ref": "refs/remotes/origin/old",
                "name": "old",
                "kind": "remote_branch",
                "commit_sha": "b" * 40,
                "class": "ANCESTOR_OF_BASELINE_AHEAD_ZERO",
                "ahead": 0,
                "behind": 10,
                "semantic_review_required": False,
            },
            {
                "ref": "refs/remotes/origin/feature/a",
                "name": "feature/a",
                "kind": "remote_branch",
                "commit_sha": "c" * 40,
                "class": "DESCENDANT_OF_BASELINE",
                "ahead": 2,
                "behind": 0,
                "semantic_review_required": True,
            },
            {
                "ref": "refs/tags/v1",
                "name": "v1",
                "kind": "tag",
                "commit_sha": "d" * 40,
                "class": "DIVERGED_FROM_BASELINE",
                "ahead": 1,
                "behind": 1,
                "semantic_review_required": True,
            },
        ],
    }


class LiveDivergedBranchCohortTests(unittest.TestCase):
    def test_only_non_ancestor_remote_branches_enter_cohort(self):
        payload = MODULE.build_cohort(census(), b'{"fixture":1}', 123)
        self.assertEqual(payload["cohort_size"], 1)
        self.assertEqual(payload["refs"], ["refs/remotes/origin/feature/a"])
        self.assertEqual(payload["source_branch_ref_count"], 3)
        self.assertEqual(payload["source_tag_ref_count"], 1)
        self.assertEqual(payload["non_ancestor_tag_count"], 1)
        self.assertFalse(payload["claim_allowed"])
        self.assertFalse(payload["publication_ready"])

    def test_anonymous_ref_blocks_cohort_creation(self):
        data = census()
        data["anonymous_remainder"] = 1
        with self.assertRaises(MODULE.CohortError):
            MODULE.build_cohort(data, b"{}", 123)

    def test_mismatched_ref_denominator_blocks_cohort_creation(self):
        data = census()
        data["current_observed_ref_count"] = 5
        with self.assertRaises(MODULE.CohortError):
            MODULE.build_cohort(data, b"{}", 123)

    def test_claim_allowed_true_blocks_cohort_creation(self):
        data = census()
        data["claim_allowed"] = True
        with self.assertRaises(MODULE.CohortError):
            MODULE.build_cohort(data, b"{}", 123)

    def test_inconsistent_semantic_review_flag_blocks_cohort_creation(self):
        data = census()
        data["refs"][2]["semantic_review_required"] = False
        with self.assertRaises(MODULE.CohortError):
            MODULE.build_cohort(data, b"{}", 123)

    def test_duplicate_refs_block_cohort_creation(self):
        data = census()
        data["refs"][3]["ref"] = data["refs"][2]["ref"]
        with self.assertRaises(MODULE.CohortError):
            MODULE.build_cohort(data, b"{}", 123)

    def test_unknown_ref_kind_or_class_blocks_cohort_creation(self):
        data = census()
        data["refs"][2]["kind"] = "unknown"
        with self.assertRaises(MODULE.CohortError):
            MODULE.build_cohort(data, b"{}", 123)
        data = census()
        data["refs"][2]["class"] = "UNKNOWN"
        with self.assertRaises(MODULE.CohortError):
            MODULE.build_cohort(data, b"{}", 123)


if __name__ == "__main__":
    unittest.main()
