"""Integration custody gate: exact V4 code/test bytes and open gap preservation."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAP = ROOT / "data/contracts/rll_pcl_integration_map.v1.json"

class PCLIntegrationMap(unittest.TestCase):
    def setUp(self):
        self.m = json.loads(MAP.read_text(encoding="utf-8"))

    def test_claim_boundary(self):
        self.assertIs(self.m["claim_allowed"], False)
        self.assertTrue(all(p["claim_allowed"] is False for p in self.m["pending"]))

    def test_unique_inventory_and_bytes(self):
        files = self.m["files"]
        self.assertEqual(len({f["path"] for f in files}), 10)
        self.assertEqual(len(files), 10)
        for f in files:
            raw = (ROOT / f["path"]).read_bytes()
            digest = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\x00" + raw).hexdigest()
            self.assertEqual(digest, f["git_blob_sha1"], f["path"])

    def test_unit_test_inventory(self):
        self.assertEqual(sum(f.get("expected_unit_tests", 0) for f in self.m["files"]), 195)

    def test_gap_coverage(self):
        pending = self.m["pending"]
        self.assertEqual([p["id"] for p in pending], [f"P{i:02d}" for i in range(1,24)])
        self.assertEqual(sum(p["priority"] == "P0" for p in pending), 6)
        self.assertEqual({g for p in pending for g in p["parent_gates"]},
                         {f"G{i:02d}" for i in range(1,17)} | {f"S{i:02d}" for i in range(1,14)})
        self.assertTrue(all(p["acceptance"] and p["state"] for p in pending))

    def test_reference_paths(self):
        for ref in self.m["predecessor_refs"]:
            self.assertTrue((ROOT / ref["path"]).is_file(), ref["path"])

    def test_promotion_route(self):
        self.assertEqual(self.m["promotion_route"], ["work", "rll/lab", "rll/integration", "rll/release", "main"])
