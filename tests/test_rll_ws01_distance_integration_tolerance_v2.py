import math
import unittest
from unittest.mock import patch

from rx import cosmology
from tools import rll_ws01_distance_integration_tolerance_v2 as gate
from tools import rll_ws01_distance_v2 as uniform


class WS01DyadicTests(unittest.TestCase):
    def test_contract_identity_is_distinct_from_uniform_successor(self):
        self.assertNotEqual(gate.CONTRACT, uniform.CONTRACT)
        with patch.object(gate, "CONTRACT", uniform.CONTRACT):
            with self.assertRaisesRegex(ValueError, "DYADIC_CONTRACT_IDENTITY_MISMATCH"):
                gate.build()

    def test_partition_preserves_exact_even_budget_and_coverage(self):
        for z in (0.01, 1.0, 1.5, 3.0, 10.0, 1100.0):
            with self.subTest(z=z):
                segments = gate.partition(z, 4096)
                self.assertEqual(sum(n for _, _, n in segments), 4096)
                self.assertEqual(segments[0][0], 0)
                self.assertEqual(segments[-1][1], z)
                self.assertTrue(all(a < b and n >= 2 and n % 2 == 0 for a, b, n in segments))
                self.assertTrue(all(a[1] == b[0] for a, b in zip(segments, segments[1:])))
        self.assertEqual(gate.partition(0, 4096), [])

    def test_malformed_or_insufficient_budget_rejected(self):
        for z, n in ((-1, 4096), (math.inf, 4096), (math.nan, 4096),
                     (1100, 2), (1, 3), (1, True), (1, 0)):
            with self.subTest(z=z, n=n):
                with self.assertRaises(ValueError):
                    gate.partition(z, n)

    def test_constant_integrand_and_invalid_e2(self):
        with patch.object(cosmology, "e2", return_value=4.0):
            self.assertAlmostEqual(gate.distance("LCDM", 1100.0, [70.0], 4096),
                                   cosmology.C_KMS / 70.0 * 550.0, places=8)
        for val in (0.0, -1.0, math.nan, math.inf):
            with patch.object(cosmology, "e2", return_value=val):
                with self.assertRaisesRegex(ValueError, "INVALID_E2"):
                    gate.distance("LCDM", 1.0, [70.0], 16)

    def test_full_successor_execution_retains_v1_and_claim_boundary(self):
        before = cosmology.ORAD
        result = gate.build()
        self.assertEqual(cosmology.ORAD, before)
        self.assertFalse(result["claim_allowed"])
        self.assertEqual(result["row_count"], 33)
        self.assertEqual(result["v1_state"], "FAIL_PREREGISTERED_DISTANCE_TOLERANCE")
        self.assertTrue(result["v1_failures"])
        self.assertTrue(all(row["panel_count"] == 4096 for row in result["rows"]))
        self.assertEqual(result["state"], "PASS_SCOPED_V2")
        self.assertEqual(result["failures"], [])


if __name__ == "__main__":
    unittest.main()
