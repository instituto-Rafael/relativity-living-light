import unittest
from tools.rll_ws01_adaptive_numerical_recovery import load_policy, tolerance_ok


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


if __name__ == "__main__":
    unittest.main()
