from __future__ import annotations

import copy
import json
import unittest

from tools.ci import rll_model_bifurcation_gate_v1 as gate


def contract() -> dict:
    return json.loads(gate.CONTRACT.read_text(encoding="utf-8"))


def branch_contract() -> dict:
    return json.loads(gate.BRANCH_CONTRACT.read_text(encoding="utf-8"))


class RllModelBifurcationGateV1Tests(unittest.TestCase):
    def test_canonical_contract_passes_scoped_gate(self) -> None:
        self.assertEqual(gate.validate(contract()), [])

    def test_branch_set_is_complete_and_no_winner_is_selected(self) -> None:
        data = contract()
        self.assertEqual(set(data["branches"]), gate.EXPECTED_BRANCHES)
        self.assertTrue(data["selected_physical_winner"].startswith("TOKEN_VAZIO_"))
        self.assertIs(data["claim_allowed"], False)

    def test_untyped_gap_is_rejected(self) -> None:
        data = copy.deepcopy(contract())
        data["branches"]["C"]["gaps"][0] = "unknown"
        self.assertTrue(any(error.startswith("UNTYPED_GAP:C:") for error in gate.validate(data)))

    def test_point_evaluation_cannot_be_promoted_to_fit(self) -> None:
        data = copy.deepcopy(contract())
        data["comparison_contract"]["point_evaluation_is_fit"] = True
        self.assertIn("POINT_EVALUATION_PROMOTED_TO_FIT", gate.validate(data))

    def test_open_branch_cannot_self_promote(self) -> None:
        data = copy.deepcopy(contract())
        data["branches"]["S"]["status"] = "PASS"
        self.assertIn("OPEN_BRANCH_FALSELY_PROMOTED:S", gate.validate(data))

    def test_global_pass_is_forbidden(self) -> None:
        data = copy.deepcopy(contract())
        data["branches"]["F"]["status"] = "PASS_GLOBAL"
        self.assertIn("FORBIDDEN_GLOBAL_PASS:F", gate.validate(data))

    def test_branch_contract_is_complete_and_fail_closed(self) -> None:
        self.assertEqual(gate.validate_branch_contract(branch_contract()), [])

    def test_interaction_sign_invariant_cannot_be_silently_reversed(self) -> None:
        data = copy.deepcopy(branch_contract())
        data["core"]["sign_invariant"] = "q_s>=0"
        self.assertIn("INTERACTION_SIGN_INVARIANT_MISSING", gate.validate_branch_contract(data))

    def test_e1_e2_e3_are_distinct_and_required(self) -> None:
        data = copy.deepcopy(branch_contract())
        del data["result_relation_types"]["E2"]
        self.assertIn("RESULT_RELATION_TYPES_INCOMPLETE", gate.validate_branch_contract(data))


    def test_contract_cannot_remove_own_required_fields(self) -> None:
        data = branch_contract()
        data["required_contract_fields"] = []
        data["branches"]["C"] = {}
        errors = gate.validate_branch_contract(data)
        self.assertIn("REQUIRED_CONTRACT_FIELDS_DRIFT", errors)
        self.assertTrue(any(x.startswith("BRANCH_CONTRACT_MISSING_FIELDS:C:") for x in errors))

    def test_global_gates_cannot_be_replaced_by_unrelated_true(self) -> None:
        data = contract()
        data["global_gates"] = {"unrelated": True}
        self.assertIn("GLOBAL_GATES_NOT_FAIL_CLOSED", gate.validate(data))

    def test_relation_labels_cannot_exchange_meanings(self) -> None:
        data = branch_contract()
        data["result_relation_types"]["E1"] = data["result_relation_types"]["E3"]
        self.assertIn("RESULT_RELATION_TYPES_INCOMPLETE", gate.validate_branch_contract(data))

    def test_comparison_states_cannot_be_erased(self) -> None:
        data = contract()
        data["comparison_contract"]["required_states"].remove("EVIDENCE")
        self.assertIn("COMPARISON_STATES_INCOMPLETE", gate.validate(data))

    def test_malformed_gaps_are_typed_failures(self) -> None:
        for value in ([], None, {}, "TOKEN_VAZIO_X", [None], [" "]):
            data = contract()
            data["branches"]["C"]["gaps"] = value
            self.assertIn("INVALID_OR_EMPTY_GAPS:C", gate.validate(data))

    def test_malformed_contract_records_are_typed_failures(self) -> None:
        for value in (None, [], 3, "bad"):
            self.assertTrue(gate.validate(value))
            self.assertTrue(gate.validate_branch_contract(value))
        for value in ([None], [" "], None, {}):
            data = branch_contract()
            data["branches"]["C"]["data_covariance"] = value
            self.assertIn("BRANCH_CONTRACT_EMPTY_FIELD:C:data_covariance", gate.validate_branch_contract(data))
        data = branch_contract()
        data["core"] = None
        self.assertIn("INVALID_CORE", gate.validate_branch_contract(data))
        data = branch_contract()
        data["branches"]["C"] = None
        self.assertIn("INVALID_BRANCH_CONTRACT:C", gate.validate_branch_contract(data))
        data = contract()
        data["branches"]["C"]["urgency"] = []
        self.assertIn("UNTYPED_URGENCY:C", gate.validate(data))


if __name__ == "__main__":
    unittest.main()
