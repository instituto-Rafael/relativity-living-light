"""Regression contract for the integrated governance wrapper (no real-data claims)."""
import importlib.util
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("governance", ROOT / "tools/run_rll_academic_claim_governance.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)


class GovernanceContract(unittest.TestCase):
    def test_read_only_calls_each_checker_once(self):
        with patch.object(sys, "argv", ["gate", "--no-write"]), patch.object(gate, "run_cmd") as run, patch.object(gate, "write_gate_report") as write, patch.object(gate, "load_json") as load:
            gate.main()
        self.assertEqual(run.call_count, 2)
        validator, scanner = [c.args[0] for c in run.call_args_list]
        self.assertEqual(validator, [sys.executable, "tools/validate_academic_parameter_registry.py"])
        self.assertEqual(scanner, [sys.executable, "tools/scan_rll_model_evidence.py", "--input", str(gate.DEFAULT_INPUT), "--registry", str(gate.DEFAULT_REGISTRY), "--json-out", str(gate.DEFAULT_JSON), "--md-out", str(gate.DEFAULT_MD), "--no-write"])
        write.assert_not_called()
        load.assert_not_called()

    def test_validator_failure_stops_scanner(self):
        with patch.object(sys, "argv", ["gate", "--no-write"]), patch.object(gate, "run_cmd", side_effect=SystemExit(7)) as run:
            with self.assertRaises(SystemExit) as error:
                gate.main()
        self.assertEqual(error.exception.code, 7)
        self.assertEqual(run.call_count, 1)

    def test_scanner_failure_propagates(self):
        with patch.object(sys, "argv", ["gate", "--no-write"]), patch.object(gate, "run_cmd", side_effect=[None, SystemExit(9)]) as run:
            with self.assertRaises(SystemExit) as error:
                gate.main()
        self.assertEqual(error.exception.code, 9)
        self.assertEqual(run.call_count, 2)


if __name__ == "__main__":
    unittest.main()
