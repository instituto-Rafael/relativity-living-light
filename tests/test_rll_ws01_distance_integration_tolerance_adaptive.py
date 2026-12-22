import unittest
from tools.rll_ws01_distance_integration_tolerance_adaptive import build, load
from tools.rll_ws01_adaptive_numerical_recovery import build as build_adaptive

class WS01DistanceToleranceTests(unittest.TestCase):
    def test_contract_is_fail_closed_and_preregistered(self):
        c=load()
        self.assertEqual(c["state"],"PREREGISTERED_BEFORE_SUCCESSOR_EXECUTION")
        self.assertFalse(c["claim_allowed"])
        self.assertEqual(c["tolerance"]["rtol"],1e-6)
        self.assertEqual(c["tolerance"]["atol_mpc"],0.001)
        self.assertEqual(c["steps"]["coarse"],1024)
        self.assertEqual(c["steps"]["fine"],4096)
        self.assertEqual(c["steps"]["reference_trapezoid"],16384)

    def test_adaptive_ladder_preserves_frozen_initial_resolution(self):
        source=load()
        receipt=build_adaptive()
        first=receipt["levels_observed"][0]
        self.assertEqual(first["steps_coarse"],source["steps"]["coarse"])
        self.assertEqual(first["steps_fine"],source["steps"]["fine"])
        self.assertEqual(first["steps_reference_trapezoid"],source["steps"]["reference_trapezoid"])
        self.assertFalse(receipt["claim_allowed"])
        self.assertFalse(receipt["tolerance_changed"])

    def test_execution_is_all_or_nothing_at_selected_adaptive_rung(self):
        r=build()
        self.assertFalse(r["claim_allowed"])
        self.assertEqual(r["row_count"],33)
        self.assertEqual(r["state"],"PASS_PREREGISTERED_DISTANCE_TOLERANCE")
        self.assertFalse(r["adaptive_recovery"]["tolerance_changed"])
        self.assertFalse(r["adaptive_recovery"]["parameter_fit_performed"])
        self.assertEqual(r["steps"]["fine"],r["adaptive_recovery"]["selected_resolution"])
        self.assertIn(r["steps"]["fine"],r["adaptive_recovery"]["resolution_ladder"])
        self.assertTrue(all(all(row["checks"].values()) for row in r["rows"]))
        self.assertEqual(r["tolerance"],load()["tolerance"])

if __name__=="__main__":
    unittest.main()
