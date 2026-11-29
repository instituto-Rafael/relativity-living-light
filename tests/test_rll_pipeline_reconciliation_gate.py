"""Negative controls for the read-only RLL pipeline reconciliation gate."""
from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools.rll_pipeline_reconciliation_gate import (
    ROOT, ancestry_probe, evaluate, missing_type, verify_job_graph,
)


class PipelineReconciliationGateTests(unittest.TestCase):
    def test_null_states_are_not_interchangeable(self):
        self.assertEqual(missing_type(None, supplied=False), "TOKEN_VAZIO_ABSENT")
        self.assertEqual(missing_type(None), "TOKEN_VAZIO_NULL")
        self.assertEqual(missing_type(""), "TOKEN_VAZIO_EMPTY_STRING")
        self.assertEqual(missing_type("   "), "TOKEN_VAZIO_WHITESPACE")
        self.assertEqual(missing_type(False), "EXPLICIT_FALSE")
        self.assertEqual(missing_type(0), "EXPLICIT_ZERO")
        self.assertEqual(missing_type("0"), "PRESENT")

    def test_dependency_graph_has_direction(self):
        d = {"jobs": {"source": {}, "validate": {"needs": "source"},
                      "receipt": {"needs": ["validate"]}}}
        edges, warnings = verify_job_graph(d, "a.yml", Path("."))
        self.assertEqual([(x["from"], x["to"]) for x in edges],
                         [("a.yml#source", "a.yml#validate"),
                          ("a.yml#validate", "a.yml#receipt")])
        self.assertFalse(warnings)

    def test_missing_job_rejected(self):
        with self.assertRaisesRegex(ValueError, "missing job"):
            verify_job_graph({"jobs": {"run": {"needs": "typo"}}},
                             "b.yml", Path("."))

    def test_cycle_rejected(self):
        with self.assertRaisesRegex(ValueError, "cycle"):
            verify_job_graph({"jobs": {"a": {"needs": "b"},
                                       "b": {"needs": "a"}}},
                             "c.yml", Path("."))

    def test_self_dependency_rejected(self):
        with self.assertRaisesRegex(ValueError, "depends on itself"):
            verify_job_graph({"jobs": {"a": {"needs": "a"}}},
                             "c.yml", Path("."))

    def test_dynamic_job_dependency_is_typed_not_guessed(self):
        edges, warnings = verify_job_graph(
            {"jobs": {"run": {"needs": "$"+"{{ matrix.dynamic }}"}}},
            "d.yml", Path("."))
        self.assertFalse(edges)
        self.assertEqual(warnings, ["TOKEN_VAZIO_DYNAMIC_NEEDS:d.yml:run"])

    def test_reusable_target_missing_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "missing workflow"):
                verify_job_graph(
                    {"jobs": {"reuse": {"uses": "./.github/workflows/missing.yml"}}},
                    "caller.yml", Path(directory))

    def test_reusable_requires_workflow_call(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / ".github/workflows/target.yml"
            path.parent.mkdir(parents=True)
            path.write_text('name: target\n"on":\n  workflow_dispatch:\njobs:\n  a:\n    runs-on: ubuntu-latest\n    steps:\n      - run: echo x\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "lacks workflow_call"):
                verify_job_graph(
                    {"jobs": {"reuse": {"uses": "./.github/workflows/target.yml"}}},
                    "caller.yml", Path(directory))

    def test_absent_ancestry_is_typed_not_zero(self):
        with tempfile.TemporaryDirectory() as directory:
            result = ancestry_probe(Path(directory))
        self.assertFalse(result["remote_fetch_performed"])
        self.assertTrue(all(x["left_only"] is None and x["right_only"] is None
                            for x in result["pairs"]))
        self.assertTrue(all(x["state"].startswith("TOKEN_VAZIO")
                            for x in result["pairs"]))

    def test_existing_repository_scope_and_claim_boundary(self):
        report, valid = evaluate(ROOT)
        self.assertEqual(report["schema"], "rll.pipeline_reconciliation.v1")
        self.assertFalse(report["claim_allowed"])
        self.assertFalse(report["merge_allowed"])
        self.assertEqual(report["publication_effect"], "NONE")
        self.assertGreaterEqual(len(report["workflow_nodes"]), 6)
        self.assertGreaterEqual(len(report["catalog_profiles"]), 7)
        self.assertEqual(report["workflow_contract"]["decision"], "PASS")
        self.assertTrue(valid, report["blocking_residuals"])


if __name__ == "__main__":
    unittest.main()
