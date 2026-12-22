import hashlib
import json
import unittest
from unittest.mock import patch

from rx import cosmology

from tools.rll_ws01_adaptive_numerical_recovery import (
    evaluate_level,
    load_policy,
    summarize_level,
    tolerance_ok,
)


class WS01AdaptiveNumericalRecoveryTests(unittest.TestCase):
    def test_policy_is_preregistered_fail_closed(self):
        policy, source = load_policy()
        self.assertEqual(policy["state"], "PREREGISTERED_EXECUTABLE_FAIL_CLOSED")
        self.assertFalse(policy["claim_allowed"])
        self.assertFalse(source["claim_allowed"])
        self.assertEqual(policy["resolution_ladder"], [4096, 8192, 16384, 32768, 65536])
        self.assertEqual(policy["resolution_ladder"][0], source["steps"]["fine"])
        self.assertEqual(source["steps"]["coarse"], 1024)
        self.assertEqual(source["steps"]["reference_trapezoid"], 16384)

    def test_adaptation_scope_is_numerical_only(self):
        policy, _ = load_policy()
        immutable = policy["adaptation_policy"]["immutable"]
        self.assertIn("preregistered rtol", immutable)
        self.assertIn("preregistered atol_mpc", immutable)
        self.assertEqual(policy["adaptation_policy"]["fit_parameter_adaptation"], "NOT_PERFORMED")
        self.assertEqual(policy["adaptation_policy"]["posthoc_tolerance_change"], "PROHIBITED")

    def test_original_tolerance_is_not_relaxed(self):
        _, source = load_policy()
        self.assertEqual(source["tolerance"]["rtol"], 1e-6)
        self.assertEqual(source["tolerance"]["atol_mpc"], 0.001)
        self.assertTrue(tolerance_ok(10.00001, 10.0, 1e-6, 0.001))
        self.assertFalse(tolerance_ok(10.002, 10.0, 1e-6, 0.001))

    def test_rung_summary_preserves_each_failed_row_and_digest(self):
        failures = [
            {"model": "LCDM", "z": 0.5, "failed_checks": ["fine_vs_direct_z_simpson"]},
            {"model": "RLL_PROBE", "z": 2.0, "failed_checks": ["coarse_vs_fine"]},
        ]
        result = {
            "steps_fine": 4096,
            "steps_coarse": 1024,
            "steps_reference_trapezoid": 16384,
            "row_count": 33,
            "state": "FAIL_PREREGISTERED_DISTANCE_TOLERANCE",
            "max_relative_fine_vs_trapezoid": 0.0,
            "max_relative_fine_vs_direct": 0.0,
            "max_relative_coarse_vs_fine": 0.0,
            "failure_count": len(failures),
            "failures": failures,
            "rows": [],
        }
        summary = summarize_level(result)
        self.assertEqual(summary["failure_details"], failures)
        self.assertEqual(summary["failure_count"], len(summary["failure_details"]))
        expected = json.dumps(
            failures, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
        self.assertEqual(summary["failure_details_sha256"], hashlib.sha256(expected).hexdigest())

    def test_passed_rung_has_empty_failure_details(self):
        result = {
            "steps_fine": 8192,
            "steps_coarse": 4096,
            "steps_reference_trapezoid": 32768,
            "row_count": 33,
            "state": "PASS_PREREGISTERED_DISTANCE_TOLERANCE",
            "max_relative_fine_vs_trapezoid": 0.0,
            "max_relative_fine_vs_direct": 0.0,
            "max_relative_coarse_vs_fine": 0.0,
            "failure_count": 0,
            "failures": [],
            "rows": [],
        }
        summary = summarize_level(result)
        self.assertEqual(summary["failure_count"], 0)
        self.assertEqual(summary["failure_details"], [])


    @staticmethod
    def _minimal_source():
        return {
            "omega_r": 9.18e-5,
            "tolerance": {"rtol": 1e-6, "atol_mpc": 0.001},
            "steps": {"fine": 4, "coarse": 2},
            "models": {"LCDM": [67.4, 0.315, 0.02236, 0.8]},
            "redshift_grid": [0.5],
        }

    def test_evaluate_level_restores_global_omega_r_after_success(self):
        original_orad = cosmology.ORAD
        try:
            cosmology.ORAD = 9.1e-5
            with patch.object(cosmology, "comoving_distance_mpc", return_value=1.0), \
                 patch("tools.rll_ws01_adaptive_numerical_recovery.distance_trapezoid_log1p", return_value=1.0):
                result = evaluate_level(self._minimal_source(), 4)
            self.assertEqual(result["state"], "PASS_PREREGISTERED_DISTANCE_TOLERANCE")
            self.assertEqual(cosmology.ORAD, 9.1e-5)
        finally:
            cosmology.ORAD = original_orad

    def test_evaluate_level_restores_global_omega_r_after_exception(self):
        original_orad = cosmology.ORAD
        try:
            cosmology.ORAD = 9.1e-5
            with patch.object(cosmology, "comoving_distance_mpc", side_effect=RuntimeError("sentinel")):
                with self.assertRaisesRegex(RuntimeError, "sentinel"):
                    evaluate_level(self._minimal_source(), 4)
            self.assertEqual(cosmology.ORAD, 9.1e-5)
        finally:
            cosmology.ORAD = original_orad

if __name__ == "__main__":
    unittest.main()
