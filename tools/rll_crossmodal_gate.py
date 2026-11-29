"""Fail-closed validator for the public research intake. Python stdlib only."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "contracts" / "rll_crossmodal_hypothesis_intake.v1.json"

def validate(doc):
    assert doc.get("schema") == "rll.crossmodal.hypothesis_intake.v1"
    assert doc.get("claim_allowed") is False
    assert len(doc.get("lanes", [])) == 7
    assert len(doc.get("seven_semantic_directions", [])) == 7
    assert len(doc.get("hypotheses", [])) == 28
    assert doc.get("gates", {}).get("SENSITIVE_DATA") == "FORBIDDEN_IN_PUBLIC_REPO"
    lanes = {v["id"] for v in doc["lanes"]}
    assert len(lanes) == 7
    assert {v["mode"] for v in doc["lanes"]} == {"PARALLEL_INDEPENDENT_NO_CAUSAL_TRANSFER"}
    ids = set()
    for h in doc["hypotheses"]:
        assert h["id"] not in ids
        ids.add(h["id"])
        assert h["lane"] in lanes
        assert h["claim_state"] == "HYPOTHESIS_NOT_TESTED"
        assert h["evidence_state"] == "TOKEN_VAZIO_DATA"
        assert h["prohibited_promotion"] is True
        assert h["clinical_use"] is False
        assert h["falsifier"] and h["measurement"] and h["evidence_refs"]
    return dict(Counter(v["lane"] for v in doc["hypotheses"]))

def main():
    document = json.loads(DATA.read_text(encoding="utf-8"))
    counts = validate(document)
    import copy
    attacks = [
        lambda d: d.update(claim_allowed=True),
        lambda d: d["hypotheses"][0].update(evidence_state="PASS"),
        lambda d: d["hypotheses"][1].update(clinical_use=True),
        lambda d: d["hypotheses"][2].update(lane="INVALID"),
    ]
    for idx, attack in enumerate(attacks):
        changed = copy.deepcopy(document)
        attack(changed)
        try:
            validate(changed)
        except (AssertionError, KeyError, TypeError):
            pass
        else:
            raise AssertionError("negative control accepted: " + str(idx))
    print(json.dumps({"structural": "PASS_SCOPED", "negative_controls": 4, "lanes": counts, "claim_allowed": False},sort_keys=True))

if __name__ == "__main__":
    main()
