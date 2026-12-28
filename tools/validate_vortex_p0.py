#!/usr/bin/env python3
"""Bounded P0 validator for the Vortex formal-state contract."""
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
CONTRACT = ROOT / "vortex_p0_contract.json"


def canonical(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def main() -> int:
    raw = CONTRACT.read_text(encoding="utf-8")
    data = json.loads(raw)
    gates = {gate["id"]: gate for gate in data["gates"]}
    checks: dict[str, bool] = {}

    checks["schema_present"] = data["schema_version"] == "VORTEX-P0-1.0"
    checks["claim_closed"] = data["claim_allowed"] is False
    checks["observable_complete"] = all(
        data["observable"].get(key)
        for key in ("id", "horizon", "dynamics", "reconstruction")
    )
    checks["recluse_unknown_typed"] = (
        data["sequences"]["RECLUSAO"]["rule"] is None
        and data["sequences"]["RECLUSAO"]["state"] == "TOKEN_VAZIO_RECURRENCE"
    )
    checks["duplicate_values_keep_identity"] = (
        data["sequences"]["FIBONACCI"]["values"][1]
        == data["sequences"]["FIBONACCI"]["values"][2]
    )
    checks["index_preserved"] = data["state_schema"][1] == "n"
    checks["f0_volume_separated"] = (
        data["geometry"]["seed_value_F0"] == 0
        and data["geometry"]["seed_volume_V0"] > 0
    )
    checks["vector_order_explicit"] = data["matrices"]["vector_order"] == [
        "sequence_id", "n", "value", "geometry", "dynamics", "provenance"
    ]
    checks["authority_remains_blocked"] = data["authority"]["producer_map"] is None
    checks["physical_boundary_closed"] = (
        "claim_allowed=false" in data["claim_boundary"]
        and data["observable"]["physical_interpretation"] == "BLOCKED"
    )
    checks["roundtrip_canonical"] = json.loads(canonical(data)) == data

    gate_states = {gate_id: gate["state"] for gate_id, gate in gates.items()}
    expected_states = {
        "P0-1": "PASS_SCOPED",
        "P0-2": "BLOCKED_TOKEN_VAZIO_RECURRENCE",
        "P0-3": "PASS_SCOPED",
        "P0-4": "PASS_SCOPED",
        "P0-5": "BLOCKED_TOKEN_VAZIO_AUTHORITY_UNVERIFIED",
        "P0-6": "PASS_SCOPED",
    }
    checks["gate_states_typed"] = gate_states == expected_states

    passed = sum(checks.values())
    result = {
        "contract": data["record_id"],
        "classification": "TESTED_LOCAL",
        "claim_allowed": False,
        "checks_passed": passed,
        "checks_total": len(checks),
        "checks": checks,
        "gate_states": gate_states,
        "overall": "PASS_SCOPED_WITH_TYPED_BLOCKERS" if all(checks.values()) else "FAIL",
        "blockers": [
            "P0-2: RECLUSAO recurrence remains TOKEN_VAZIO",
            "P0-5: cross-source authority remains TOKEN_VAZIO",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
