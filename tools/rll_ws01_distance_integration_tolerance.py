#!/usr/bin/env python3
from __future__ import annotations
import argparse, json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
import sys
if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
from rx.kernel import dump_json
from tools.rll_ws01_adaptive_numerical_recovery import build as build_adaptive

CONTRACT=ROOT/"data/contracts/rll_ws01_distance_integration_tolerance.v1.json"
OUT=ROOT/"artifacts/science/background/RLL_WS01_DISTANCE_INTEGRATION_TOLERANCE_RECEIPT.json"

def load():
    x=json.loads(CONTRACT.read_text(encoding="utf-8"))
    if x.get("state")!="PREREGISTERED_BEFORE_SUCCESSOR_EXECUTION":
        raise ValueError("tolerance contract not preregistered")
    if x.get("claim_allowed") is not False:
        raise ValueError("claim boundary drift")
    return x

def build():
    # The original contract remains the authority for data, model vectors,
    # redshift grid and tolerances. Its fixed fine resolution is the first
    # preregistered adaptive rung; only numerical resolution may then advance.
    contract=load()
    recovery=build_adaptive()
    final=recovery.get("final_level")
    if not isinstance(final,dict):
        raise ValueError("adaptive recovery did not produce a final level")
    passed=final.get("state")=="PASS_PREREGISTERED_DISTANCE_TOLERANCE"
    if recovery.get("source_tolerance") != contract["tolerance"]:
        raise ValueError("adaptive runner changed the frozen source tolerance")
    if recovery.get("claim_allowed") is not False or recovery.get("tolerance_changed") is not False:
        raise ValueError("adaptive recovery claim/tolerance boundary drift")
    selected={
        "coarse":int(final["steps_coarse"]),
        "fine":int(final["steps_fine"]),
        "reference_trapezoid":int(final["steps_reference_trapezoid"]),
    }
    return {
        "schema":"rll.ws01_distance_integration_tolerance_receipt.v1",
        "state":"PASS_PREREGISTERED_DISTANCE_TOLERANCE" if passed else "FAIL_PREREGISTERED_DISTANCE_TOLERANCE",
        "claim_allowed":False,
        "promotion_scope":"NUMERICAL_INTEGRATION_ONLY" if passed else "NONE",
        "contract":str(CONTRACT.relative_to(ROOT)),
        "tolerance":contract["tolerance"],
        "steps":selected,
        "row_count":int(final["row_count"]),
        "max_relative_fine_vs_trapezoid":final["max_relative_fine_vs_trapezoid"],
        "max_relative_fine_vs_direct":final["max_relative_fine_vs_direct"],
        "max_relative_coarse_vs_fine":final["max_relative_coarse_vs_fine"],
        "failures":final["failures"],
        "rows":final["rows"],
        "adaptive_recovery":{
            "state":recovery["state"],
            "policy_sha256":recovery["adaptive_policy_sha256"],
            "executor_sha256":recovery["executor_sha256"],
            "resolution_ladder":recovery["resolution_ladder"],
            "levels_observed":recovery["levels_observed"],
            "selected_resolution":selected["fine"],
            "tolerance_changed":False,
            "parameter_fit_performed":False,
        },
        "boundary":"PASS freezes only the numerically recovered log1p_simpson resolution and original tolerance; it is not evidence for RLL physics, observational preference, posterior inference or perturbation closure."
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--write",action="store_true")
    args=ap.parse_args()
    r=build()
    if args.write: dump_json(OUT,r)
    print(json.dumps({k:r[k] for k in (
        "state","row_count","steps","max_relative_fine_vs_trapezoid",
        "max_relative_fine_vs_direct","max_relative_coarse_vs_fine","claim_allowed"
    )},indent=2))
    return 0 if r["state"].startswith("PASS") else 2

if __name__=="__main__":
    raise SystemExit(main())
