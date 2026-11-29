"""Fail-closed public scientific hypothesis intake gate (stdlib, no medical records).

A source citation is not proof that a hypothesis is true. Structural validation
never grants clinical use, scientific promotion or release authority.
This gate must remain effective under Python -O (no assert statements).
"""
from __future__ import annotations

import copy
import hashlib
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


def verify_governance_sources(doc: dict[str, Any]) -> None:
    """Every claimed local governance source must exist and match its pinned blob."""
    sources = doc.get("governance_sources")
    pins = doc.get("governance_source_git_blobs")
    unknowns = doc.get("unresolved_governance_sources")
    require(isinstance(sources, list) and len(sources) >= 3
            and all(isinstance(s, str) for s in sources),
            "GOVERNANCE_SOURCE_LIST")
    require(isinstance(pins, dict) and set(pins) == set(sources)
            and len(sources) == len(set(sources)), "GOVERNANCE_PIN_SET")
    require(isinstance(unknowns, list) and len(unknowns) >= 2,
            "UNRESOLVED_SOURCE_LEDGER")
    for path_string in sources:
        rel = Path(path_string)
        require(not rel.is_absolute() and ".." not in rel.parts
                and rel.as_posix() == path_string,
                "UNSAFE_GOVERNANCE_SOURCE_PATH")
        location = ROOT / rel
        require(location.is_file() and not location.is_symlink(),
                "TOKEN_VAZIO_GOVERNANCE_SOURCE_MISSING:" + path_string)
        expected = pins[path_string]
        require(isinstance(expected, str)
                and re.fullmatch(r"[0-9a-f]{40}", expected),
                "INVALID_GOVERNANCE_BLOB_PIN:" + path_string)
        content = location.read_bytes()
        actual = hashlib.sha1(
            b"blob " + str(len(content)).encode("ascii") + b"\0" + content
        ).hexdigest()
        require(actual == expected, "GOVERNANCE_SOURCE_BLOB_DRIFT:" + path_string)
    unknown_paths = set()
    for ref in unknowns:
        require(isinstance(ref, dict), "INVALID_UNRESOLVED_SOURCE")
        path_string = ref.get("path")
        require(isinstance(path_string, str) and path_string not in unknown_paths,
                "DUPLICATE_OR_INVALID_UNRESOLVED_SOURCE")
        unknown_paths.add(path_string)
        rel = Path(path_string)
        require(not rel.is_absolute() and ".." not in rel.parts
                and rel.as_posix() == path_string, "UNSAFE_UNRESOLVED_SOURCE_PATH")
        require(path_string not in sources and not (ROOT / rel).exists(),
                "UNRESOLVED_SOURCE_MISCLASSIFIED:" + path_string)
        require(ref.get("state") == "TOKEN_VAZIO_NOT_PRESENT_ON_RLL_LAB"
                and ref.get("observed_other_branch") == "main"
                and ref.get("authority_effect") == "NOT_IMPORTED_NOT_EXECUTED"
                and isinstance(ref.get("other_branch_blob_sha"), str)
                and re.fullmatch(r"[0-9a-f]{40}", ref["other_branch_blob_sha"]),
                "INVALID_UNRESOLVED_SOURCE_PROVENANCE:" + path_string)


def validate(doc: dict[str, Any]) -> dict[str, int]:
    require(isinstance(doc, dict), "TOPLEVEL_NOT_OBJECT")
    require(doc.get("schema") == SCHEMA, "SCHEMA_MISMATCH")
    require(doc.get("claim_allowed") is False, "CLAIM_PROMOTION")
    verify_governance_sources(doc)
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
