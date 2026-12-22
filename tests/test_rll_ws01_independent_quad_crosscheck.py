import unittest
from unittest.mock import patch

from scipy import __version__ as SCIPY_VERSION

from rx import cosmology
from tools.rll_ws01_independent_quad_crosscheck import (
    evaluate,
    load_contracts,
    scipy_quad_direct_distance,
    tolerance_ok,
    SOURCE_PATH,
    sha256,
)


class WS01IndependentQuadCrosscheckTests(unittest.TestCase):
    def test_contract_is_frozen_and_scoped(self):
        policy, source = load_contracts()
        self.assertEqual(policy["state"], "PREREGISTERED_BEFORE_INDEPENDENT_QUAD_EXECUTION")
        self.assertFalse(policy["claim_allowed"])
        self.assertFalse(policy["scientific_confirmation"])
        self.assertEqual(policy["reference"]["scipy_version"], SCIPY_VERSION)
        self.assertEqual(policy["candidate"]["resolution_steps"], 8192)
        self.assertEqual(source["tolerance"]["rtol"], 1e-6)
        self.assertEqual(source["tolerance"]["atol_mpc"], 0.001)
        self.assertEqual(policy["acceptance"]["row_count"], 33)

    def test_original_tolerance_formula_is_unchanged(self):
        policy, source = load_contracts()
        rtol = source["tolerance"]["rtol"]
        atol = source["tolerance"]["atol_mpc"]
        self.assertTrue(tolerance_ok(10.00001, 10.0, rtol, atol))
        self.assertFalse(tolerance_ok(10.002, 10.0, rtol, atol))
        self.assertEqual(policy["acceptance"]["tolerance_source"],
                         "data/contracts/rll_ws01_distance_integration_tolerance.v1.json")

    def test_quad_reference_matches_constant_integrand_analytic_solution(self):
        vector = [70.0, 0.3, 0.02236, 0.8]
        reference = {
            "epsabs_integral": 1e-12,
            "epsrel_integral": 1e-12,
            "limit": 1000,
        }
        with patch.object(cosmology, "e2", return_value=4.0):
            distance, error_mpc, neval, subintervals = scipy_quad_direct_distance(
                "LCDM", 2.0, vector, reference
            )
        expected = cosmology.C_KMS / 70.0
        self.assertAlmostEqual(distance, expected, places=9)
        self.assertGreaterEqual(error_mpc, 0.0)
        self.assertGreater(neval, 0)
        self.assertGreater(subintervals, 0)

    @staticmethod
    def minimal_inputs():
        source = {
            "omega_r": 9.18e-5,
            "tolerance": {"rtol": 1e-6, "atol_mpc": 0.001},
            "models": {"LCDM": [70.0, 0.3, 0.02236, 0.8]},
            "redshift_grid": [0.5],
        }
        policy = {
            "candidate": {"resolution_steps": 8192},
            "reference": {
                "algorithm": "QUADPACK adaptive Gauss-Kronrod quadrature",
                "coordinate": "direct_redshift_z",
                "epsabs_integral": 1e-12,
                "epsrel_integral": 1e-12,
                "limit": 1000,
            },
            "acceptance": {"row_count": 1},
        }
        adaptive = {
            "state": "PASS_ADAPTIVE_NUMERICAL_RECOVERY",
            "claim_allowed": False,
            "scientific_confirmation": False,
            "tolerance_changed": False,
            "source_tolerance": source["tolerance"],
            "source_contract_sha256": sha256(SOURCE_PATH),
            "final_level": {
                "state": "PASS_PREREGISTERED_DISTANCE_TOLERANCE",
                "steps_fine": 8192,
                "row_count": 1,
                "rows": [{
                    "model": "LCDM",
                    "z": 0.5,
                    "fine_log1p_simpson_mpc": 1900.0,
                }],
            },
        }
        return policy, source, adaptive

    def test_evaluate_passes_and_restores_global_radiation(self):
        policy, source, adaptive = self.minimal_inputs()
        original_orad = cosmology.ORAD
        try:
            cosmology.ORAD = 7.0e-5
            with patch(
                "tools.rll_ws01_independent_quad_crosscheck.scipy_quad_direct_distance",
                return_value=(1900.0, 1e-9, 21, 1),
            ):
                receipt = evaluate(policy, source, adaptive)
            self.assertEqual(receipt["state"], "PASS_INDEPENDENT_QUAD_CROSSCHECK")
            self.assertEqual(receipt["failure_count"], 0)
            self.assertEqual(cosmology.ORAD, 7.0e-5)
        finally:
            cosmology.ORAD = original_orad

    def test_evaluate_preserves_reference_failure_and_restores_global_radiation(self):
        policy, source, adaptive = self.minimal_inputs()
        original_orad = cosmology.ORAD
        try:
            cosmology.ORAD = 7.0e-5
            with patch(
                "tools.rll_ws01_independent_quad_crosscheck.scipy_quad_direct_distance",
                side_effect=RuntimeError("synthetic QUADPACK failure"),
            ):
                receipt = evaluate(policy, source, adaptive)
            self.assertEqual(receipt["state"], "FAIL_INDEPENDENT_QUAD_CROSSCHECK")
            self.assertEqual(receipt["failure_count"], 1)
            self.assertEqual(receipt["failures"][0]["failed_check"], "scipy_quad_execution")
            self.assertEqual(cosmology.ORAD, 7.0e-5)
        finally:
            cosmology.ORAD = original_orad


if __name__ == "__main__":
    unittest.main()
