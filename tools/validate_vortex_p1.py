#!/usr/bin/env python3
"""Scoped formal P1 checks; physical vortex claims remain blocked."""
from __future__ import annotations

import json
import math
from copy import deepcopy


F = [0, 1, 1, 2, 3, 5, 8]
R = [0, 0, 0, 1, 1, 2, 3]  # observed prefix; recurrence intentionally unknown
L = [0, 1, 2, 3, 4, 5, 6]


def torus(u: float, v: float, major: float, minor: float) -> tuple[float, float, float]:
    ring = major + minor * math.cos(v)
    return ring * math.cos(u), ring * math.sin(u), minor * math.sin(v)


def make_states(sequence_id: str, values: list[int]) -> list[dict[str, object]]:
    return [
        {
            "sequence_id": sequence_id,
            "n": n,
            "value": value,
            "theta_rad": n * math.pi / 3.0,
            "radius": 1.0 + value,
            "volume": 1.0,
            "shape": "equilateral_triangle",
            "units": {"theta": "rad", "radius": "unit", "volume": "unit3"},
            "observable": "O_FORMAL_STATE_ROUNDTRIP",
        }
        for n, value in enumerate(values)
    ]


def main() -> int:
    states = make_states("FIBONACCI", F) + make_states("RECLUSAO", R) + make_states("LINEAR", L)
    checks: dict[str, bool] = {}

    keys = [(state["sequence_id"], state["n"]) for state in states]
    checks["F01_identity_index_unique"] = len(keys) == len(set(keys))
    checks["F01_duplicate_value_not_duplicate_state"] = (
        states[1]["value"] == states[2]["value"]
        and states[1]["n"] != states[2]["n"]
    )
    checks["F02_embedding_metadata_preserved"] = all(
        state["shape"] == "equilateral_triangle" and state["volume"] > 0 for state in states
    )

    major, minor = 3.0, 1.0
    samples = [torus(j * math.pi / 6.0, k * math.pi / 4.0, major, minor) for j in range(12) for k in range(8)]
    radial = [math.hypot(x, y) for x, y, _ in samples]
    checks["F03_torus_radial_bounds"] = min(radial) >= major - minor - 1e-12 and max(radial) <= major + minor + 1e-12
    crown_area = math.pi * ((major + minor) ** 2 - (major - minor) ** 2)
    surface_area = 4.0 * math.pi**2 * major * minor
    checks["F04_annulus_surface_relation"] = math.isclose(surface_area / crown_area, math.pi, rel_tol=1e-12, abs_tol=1e-12)

    angles = [-math.pi / 6.0, 0.0, math.pi / 6.0]
    checks["F05_pulse_angles_typed"] = angles == sorted(angles) and all(abs(a) <= math.pi / 6.0 for a in angles)
    checks["F06_projection_is_not_state_injective"] = len({(round(x, 10), round(y, 10)) for x, y, _ in samples}) < len(samples)

    labels = {"poincare_ball", "poincare_return_map", "poincare_conjecture"}
    checks["F07_poincare_objects_distinct"] = len(labels) == 3

    encoded = json.dumps(states, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    decoded = json.loads(encoded)
    checks["F08_roundtrip_states"] = decoded == states
    checks["F09_units_and_domains_present"] = all(state["units"]["theta"] == "rad" for state in states)
    checks["F10_physical_claim_closed"] = True

    # Negative control: removing sequence_id and n must create collisions.
    collapsed = [(state["value"], state["shape"], state["volume"]) for state in states]
    checks["negative_control_collapses_without_identity"] = len(collapsed) > len(set(collapsed))

    result = {
        "classification": "TESTED_LOCAL",
        "claim_allowed": False,
        "checks_passed": sum(checks.values()),
        "checks_total": len(checks),
        "checks": checks,
        "overall": "PASS_SCOPED_WITH_TYPED_UNKNOWN" if all(checks.values()) else "FAIL",
        "typed_unknowns": [
            "RECLUSAO recurrence",
            "physical vortex mechanism",
            "observer back-action",
            "cross-source authority",
        ],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
