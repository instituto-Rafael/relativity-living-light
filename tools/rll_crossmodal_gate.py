"""Fail-closed public scientific hypothesis intake gate (stdlib, no medical records).

A source citation is not proof that a hypothesis is true. Structural validation
never grants clinical use, scientific promotion or release authority.
This gate must remain effective under Python -O (no assert statements).
"""
from __future__ import annotations

import copy
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "contracts" / "rll_crossmodal_hypothesis_intake.v1.json"
SCHEMA = "rll.crossmodal.hypothesis_intake.v1"
EXPECTED_LANES = frozenset(f"L{i}" for i in range(1, 8))
ID_PATTERN = re.compile(r"CX-[0-9]{3}\Z")


def require(condition: Any, reason: str) -> None:
    if not condition:
        raise ValueError("BLOCKED_CROSSMODAL_CONTRACT:" + reason)


def validate(doc: dict[str, Any]) -> dict[str, int]:
    require(isinstance(doc, dict), "TOPLEVEL_NOT_OBJECT")
    require(doc.get("schema") == SCHEMA, "SCHEMA_MISMATCH")
    require(doc.get("claim_allowed") is False, "CLAIM_PROMOTION")
    gates = doc.get("gates")
    require(isinstance(gates, dict)
            and gates.get("SENSITIVE_DATA") == "FORBIDDEN_IN_PUBLIC_REPO",
            "SENSITIVE_DATA_BOUNDARY")
    lanes = doc.get("lanes")
    directions = doc.get("seven_semantic_directions")
    hypotheses = doc.get("hypotheses")
    require(isinstance(lanes, list) and len(lanes) == 7, "LANES_COUNT")
    require(isinstance(directions, list) and len(directions) == 7
            and all(isinstance(v, str) and v.strip() for v in directions)
            and len(set(directions)) == 7, "SEMANTIC_DIRECTIONS")
    require(isinstance(hypotheses, list) and len(hypotheses) == 28,
            "HYPOTHESES_COUNT")
    require(all(isinstance(lane, dict) for lane in lanes), "LANE_NOT_OBJECT")
    ids = [lane.get("id") for lane in lanes]
    require(set(ids) == EXPECTED_LANES and len(ids) == 7, "LANE_IDS")
    require(all(lane.get("mode") == "PARALLEL_INDEPENDENT_NO_CAUSAL_TRANSFER"
                and lane.get("claim_allowed") is False for lane in lanes),
            "LANE_AUTHORITY")
    used: set[str] = set()
    counts: Counter[str] = Counter()
    for item in hypotheses:
        require(isinstance(item, dict), "HYPOTHESIS_NOT_OBJECT")
        hid = item.get("id")
        require(isinstance(hid, str) and bool(ID_PATTERN.fullmatch(hid)),
                "HYPOTHESIS_ID_FORMAT")
        require(hid not in used, "DUPLICATE_HYPOTHESIS_ID:" + hid)
        used.add(hid)
        lane = item.get("lane")
        require(lane in EXPECTED_LANES, "UNKNOWN_LANE:" + hid)
        counts[lane] += 1
        require(item.get("claim_state") == "HYPOTHESIS_NOT_TESTED"
                and item.get("evidence_state") == "TOKEN_VAZIO_DATA",
                "UNSUPPORTED_EVIDENCE_PROMOTION:" + hid)
        require(item.get("prohibited_promotion") is True
                and item.get("clinical_use") is False,
                "FORBIDDEN_CLINICAL_OR_PROMOTION:" + hid)
        for key in ("assertion_to_test", "measurement", "falsifier"):
            require(isinstance(item.get(key), str) and bool(item[key].strip()),
                    "MISSING_METHOD:" + hid + ":" + key)
        refs = item.get("evidence_refs")
        require(isinstance(refs, list) and bool(refs)
                and all(isinstance(ref, str) and ref.startswith("https://")
                        and len(ref) <= 2048 for ref in refs),
                "MISSING_OR_MALFORMED_SOURCE_REFERENCE:" + hid)
    require(all(counts.get(lane) == 4 for lane in EXPECTED_LANES),
            "UNBALANCED_PARALLEL_LANES")
    return dict(sorted(counts.items()))


def main() -> int:
    try:
        document = json.loads(DATA.read_text(encoding="utf-8"))
        counts = validate(document)
        # Negative tests are required at runtime, even with python -O.
        attacks = (
            lambda d: d.update(claim_allowed=True),
            lambda d: d["hypotheses"][0].update(evidence_state="PASS"),
            lambda d: d["hypotheses"][1].update(clinical_use=True),
            lambda d: d["hypotheses"][2].update(lane="INVALID"),
        )
        for index, attack in enumerate(attacks):
            mutant = copy.deepcopy(document)
            attack(mutant)
            try:
                validate(mutant)
            except ValueError:
                continue
            raise ValueError("NEGATIVE_TEST_ACCEPTED:" + str(index))
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        print(json.dumps({"schema": SCHEMA, "status": "BLOCKED",
                          "reason": str(exc), "claim_allowed": False}, sort_keys=True))
        return 2
    print(json.dumps({"schema": SCHEMA, "status": "PASS_SCOPED_STRUCTURE",
                      "negative_tests_rejected": 4, "lanes": counts,
                      "clinical_validation": "NOT_RUN", "claim_allowed": False,
                      "publication_effect": "NONE"}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
