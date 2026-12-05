#!/usr/bin/env python3
"""WS01 successor: segmented direct-z quadrature, not a physical-model claim."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from rx import cosmology
from rx.kernel import simpson
from tools import rll_ws01_distance_integration_tolerance as v1

CONTRACT = ROOT / "data/contracts/rll_ws01_distance_integration_tolerance.dyadic.v2.json"
DYADIC_CONTRACT_BLOB = "c4bf14d51b37419fff88b707da22061be5e22193"
OUT = ROOT / "artifacts/science/background/RLL_WS01_DISTANCE_INTEGRATION_TOLERANCE_V2_RECEIPT.json"


def partition(z: float, panels: int):
    if not math.isfinite(z) or z < 0 or type(panels) is not int or panels < 2 or panels % 2:
        raise ValueError("INVALID_DOMAIN_OR_PANEL_BUDGET")
    if z == 0:
        return []
    boundaries = [0.0]
    edge = 1.0
    while edge < z:
        boundaries.append(edge)
        edge = 2.0 * edge + 1.0
    boundaries.append(z)
    count = len(boundaries) - 1
    pairs, extra = divmod(panels // 2, count)
    if pairs < 1:
        raise ValueError("INSUFFICIENT_PANEL_BUDGET")
    return [(a, b, 2 * (pairs + (i < extra)))
            for i, (a, b) in enumerate(zip(boundaries, boundaries[1:]))]


def distance(model, z, vector, panels):
    def integrand(zz):
        e2 = cosmology.e2(model, zz, vector)
        if not math.isfinite(e2) or e2 <= 0:
            raise ValueError("INVALID_E2")
        return 1.0 / math.sqrt(e2)
    return cosmology.C_KMS / vector[0] * math.fsum(
        simpson(integrand, a, b, n) for a, b, n in partition(z, panels)
    )


def build():
    candidate_raw = CONTRACT.read_bytes()
    candidate_blob = hashlib.sha1(b"blob " + str(len(candidate_raw)).encode("ascii") + b"\0" + candidate_raw).hexdigest()
    if candidate_blob != DYADIC_CONTRACT_BLOB:
        raise ValueError("DYADIC_CONTRACT_IDENTITY_MISMATCH")
    c = json.loads(candidate_raw.decode("utf-8"))
    raw = v1.CONTRACT.read_bytes()
    parent_blob = hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()
    if (c["state"] != "SUCCESSOR_PROTOCOL_FROZEN_BEFORE_EXECUTION"
            or c["claim_allowed"] is not False
            or c["parent"]["git_blob"] != parent_blob):
        raise ValueError("CONTRACT_IDENTITY_MISMATCH")
    prev_orad = cosmology.ORAD
    try:
        old = v1.build()
        inherited = v1.load()
        if inherited["steps"]["fine"] != c["algorithm"]["fine_panels"]:
            raise ValueError("PANEL_BUDGET_DRIFT")
        rtol = inherited["tolerance"]["rtol"]
        atol = inherited["tolerance"]["atol_mpc"]
        if (rtol, atol) != (c["acceptance"]["rtol"], c["acceptance"]["atol_mpc"]):
            raise ValueError("TOLERANCE_DRIFT")
        rows = []
        for row in old["rows"]:
            label, z = row["model"], row["z"]
            model = "RLL" if label.startswith("RLL") else label
            direct = distance(model, z, inherited["models"][label], inherited["steps"]["fine"])
            fine = row["fine_log1p_simpson_mpc"]
            checks = {
                "fine_vs_trapezoid_reference": row["checks"]["fine_vs_trapezoid_reference"],
                "fine_vs_direct_z_dyadic_simpson": v1.ok(fine, direct, rtol, atol),
                "coarse_vs_fine": row["checks"]["coarse_vs_fine"],
            }
            rows.append({"model": label, "z": z, "direct_z_uniform_mpc": row["direct_z_simpson_mpc"],
                         "direct_z_dyadic_mpc": direct, "fine_log1p_simpson_mpc": fine,
                         "relative_fine_vs_dyadic": abs(fine-direct)/max(abs(direct), 1e-300),
                         "panel_count": sum(n for _, _, n in partition(z, inherited["steps"]["fine"])),
                         "checks": checks})
        failures = [r for r in rows if not all(r["checks"].values())]
        passed = (len(rows) == c["acceptance"]["row_count"] and not failures)
        return {"schema": "rll.ws01_distance_integration_tolerance_receipt.v2",
                "state": "PASS_SCOPED_V2" if passed else "FAIL_SCOPED_V2",
                "v1_state": old["state"], "v1_failures": old["failures"],
                "v1_parent_blob": parent_blob, "dyadic_contract_blob": candidate_blob, "claim_allowed": False,
                "scope": "NUMERICAL_INTEGRATION_ONLY", "row_count": len(rows),
                "max_relative_fine_vs_dyadic": max(r["relative_fine_vs_dyadic"] for r in rows),
                "failures": failures, "rows": rows}
    finally:
        cosmology.ORAD = prev_orad


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = build()
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        with OUT.open("x", encoding="utf-8") as out:
            json.dump(result, out, indent=2)
            out.write("\n")
    print(json.dumps({k: v for k, v in result.items() if k != "rows"}, indent=2))
    return 0 if result["state"] == "PASS_SCOPED_V2" else 2


if __name__ == "__main__":
    raise SystemExit(main())
