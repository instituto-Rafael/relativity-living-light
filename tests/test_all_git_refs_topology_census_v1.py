from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/audit_all_git_refs_v1.py"
spec = importlib.util.spec_from_file_location("ref_census", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AllGitRefsTopologyCensusTests(unittest.TestCase):
    def test_classify_identical(self):
        self.assertEqual(module.classify_counts(0, 0), "IDENTICAL_TO_BASELINE")

    def test_classify_absorbed_ahead_zero(self):
        self.assertEqual(module.classify_counts(12, 0), "ANCESTOR_OF_BASELINE_AHEAD_ZERO")

    def test_classify_descendant(self):
        self.assertEqual(module.classify_counts(0, 3), "DESCENDANT_OF_BASELINE")

    def test_classify_diverged(self):
        self.assertEqual(module.classify_counts(7, 2), "DIVERGED_FROM_BASELINE")

    def test_historical_denominator_is_measurement_reference_not_asserted_current_count(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertIn("HISTORICAL_DENOMINATOR = 582", source)
        self.assertIn("observed == HISTORICAL_DENOMINATOR", source)
        self.assertIn("current_observed_ref_count", source)
        self.assertIn("no ref may disappear from the census", source)


    def test_negative_comparison_counts_fail_closed(self):
        for behind, ahead in [(-1, 0), (0, -1), (-2, 3), (4, -5)]:
            with self.subTest(behind=behind, ahead=ahead):
                with self.assertRaises(ValueError):
                    module.classify_counts(behind, ahead)

    def test_ref_enumeration_preserves_branches_and_tags(self):
        rows_text = "\n".join([
            "refs/remotes/origin/main|" + "a" * 40 + "|commit",
            "refs/remotes/origin/HEAD|" + "a" * 40 + "|commit",
            "refs/remotes/origin/rll/lab|" + "b" * 40 + "|commit",
            "refs/tags/annotated-v1|" + "c" * 40 + "|tag",
        ])
        with patch.object(module, "git", return_value=rows_text):
            rows = module.enumerate_refs()
        self.assertEqual(len(rows), 3)
        self.assertEqual([row["kind"] for row in rows], [
            "remote_branch", "remote_branch", "tag"
        ])
        self.assertEqual(
            {row["ref"] for row in rows},
            {
                "refs/remotes/origin/main",
                "refs/remotes/origin/rll/lab",
                "refs/tags/annotated-v1",
            },
        )

    def test_unresolvable_tag_is_typed_not_silently_discarded(self):
        refs = [
            {
                "ref": "refs/remotes/origin/main", "name": "main",
                "kind": "remote_branch", "object_sha": "a" * 40,
                "object_type": "commit",
            },
            {
                "ref": "refs/tags/bad-object", "name": "bad-object",
                "kind": "tag", "object_sha": "b" * 40,
                "object_type": "tag",
            },
        ]

        def resolve_ref(ref):
            return None if ref == "refs/tags/bad-object" else "a" * 40

        with patch.object(module, "enumerate_refs", return_value=refs):
            with patch.object(module, "commit_sha", side_effect=resolve_ref):
                with patch.object(module, "git", return_value="0\t0"):
                    result = module.audit("refs/remotes/origin/main")

        self.assertEqual(result["current_observed_ref_count"], 2)
        self.assertEqual(result["topology_classified_count"], 2)
        self.assertEqual(result["anonymous_remainder"], 0)
        self.assertEqual(result["class_counts"]["NON_COMMIT_REF"], 1)
        self.assertEqual(result["class_counts"]["IDENTICAL_TO_BASELINE"], 1)
        self.assertEqual(result["refs"][1]["commit_sha"], None)
        self.assertIs(result["claim_allowed"], False)
        self.assertIs(result["publication_ready"], False)

if __name__ == "__main__":
    unittest.main()
