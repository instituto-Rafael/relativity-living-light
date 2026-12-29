from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GAP_PATH = ROOT / "data/governance/RLL_GAP_DECOMPOSITION_V3.json"
RETRO_PATH = ROOT / "data/governance/RLL_GAP_RETROFEEDBACK_V4.json"
RECEIPT_PATH = ROOT / "data/governance/RLL_WAVE2_RECONCILIATION_RECEIPT_20261224_V4.json"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class GrowthRouteFirstDagTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.gap = load(GAP_PATH)
        cls.retro = load(RETRO_PATH)
        cls.receipt = load(RECEIPT_PATH)
        cls.items = {item["id"]: item for item in cls.gap["items"]}

    def test_physical_route_is_unselected_and_fail_closed(self):
        self.assertEqual(self.gap["routing"]["selected_semantics"], "TOKEN_VAZIO")
        self.assertFalse(self.gap["claim_allowed"])
        self.assertFalse(self.gap["publication_ready"])
        self.assertEqual(
            self.retro["route_selection"]["status"],
            "TOKEN_VAZIO",
        )

    def test_route_selector_is_root_of_dependency_dag(self):
        route = self.items["GROWTH-SEMANTICS-ROUTE-001"]
        self.assertEqual(route["depends_on"], [])
        self.assertEqual(
            self.retro["best_next_step"]["id"],
            "GROWTH-SEMANTICS-ROUTE-001",
        )

    def test_policy_children_depend_on_route_selection(self):
        route_id = "GROWTH-SEMANTICS-ROUTE-001"
        children = {
            "GROWTH-CS2-001",
            "GROWTH-QMU-001",
            "GROWTH-SIGMA-001",
            "GROWTH-GAUGE-001",
            "GROWTH-IC-001",
        }
        for child_id in children:
            self.assertIn(route_id, self.items[child_id]["depends_on"])

    def test_conservation_is_downstream_of_all_policy_children(self):
        children = {
            "GROWTH-CS2-001",
            "GROWTH-QMU-001",
            "GROWTH-SIGMA-001",
            "GROWTH-GAUGE-001",
            "GROWTH-IC-001",
        }
        self.assertTrue(children.issubset(
            set(self.items["GROWTH-CONSERVATION-001"]["depends_on"])
        ))

    def test_cs2_is_configured_but_not_effective(self):
        cs2 = self.items["GROWTH-CS2-001"]
        self.assertEqual(cs2["status"], "CONFIGURED_CANDIDATE_NOT_EFFECTIVE")
        self.assertIn("no solver is unlocked", cs2["next_step"])

    def test_qmu_is_conditional_not_universal(self):
        qmu = self.items["GROWTH-QMU-001"]["next_step"]
        self.assertIn("route A", qmu)
        self.assertIn("route B", qmu)
        self.assertIn("route C", qmu)
        self.assertIn("Do not rank Q_mu as a universal prerequisite", qmu)

    def test_route_candidates_have_separate_conditional_paths(self):
        paths = self.retro["conditional_paths"]
        self.assertIn("A_CONSERVED_EFFECTIVE_FLUID", paths)
        self.assertIn("B_INTERACTING_SECTOR", paths)
        self.assertIn("C_PHENOMENOLOGICAL_BACKGROUND", paths)
        self.assertIn(
            "GROWTH-QMU-001",
            paths["B_INTERACTING_SECTOR"],
        )
        self.assertNotIn(
            "GROWTH-QMU-001",
            paths["C_PHENOMENOLOGICAL_BACKGROUND"],
        )

    def test_receipt_records_acyclic_order(self):
        graph = self.receipt["final_route_graph"]
        self.assertEqual(graph["root"]["id"], "GROWTH-SEMANTICS-ROUTE-001")
        self.assertEqual(graph["root"]["depends_on"], [])
        self.assertEqual(
            set(graph["conservation"]["depends_on"]),
            {
                "GROWTH-CS2-001",
                "GROWTH-QMU-001",
                "GROWTH-SIGMA-001",
                "GROWTH-GAUGE-001",
                "GROWTH-IC-001",
            },
        )
        self.assertFalse(self.receipt["epistemic"]["claim_allowed"])


if __name__ == "__main__":
    unittest.main()
