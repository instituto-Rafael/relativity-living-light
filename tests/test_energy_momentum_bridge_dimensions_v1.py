from __future__ import annotations

import unittest

from tools.validate_energy_momentum_bridge_dimensions_v1 import build


class EnergyMomentumBridgeV1BaselineTests(unittest.TestCase):
    def test_legacy_v1_audit_remains_non_authorizing(self):
        result = build()
        self.assertEqual(result["schema"], "rll.energy_momentum_dimension_gate.v1")
        self.assertFalse(result["claim_allowed"])


if __name__ == "__main__":
    unittest.main()
