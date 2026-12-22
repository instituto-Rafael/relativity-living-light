#!/usr/bin/env python3
"""Fail-closed adaptive numerical recovery for frozen WS01 distance test.
Only quadrature resolution changes; scientific inputs and tolerance remain immutable.
"""
from __future__ import annotations
import hashlib, json, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from rx import cosmology

POLICY_PATH = ROOT / "data/contracts/rll_ws01_adaptive_numerical_recovery.v1.json"
SOURCE_PATH = ROOT / "data/contracts/rll_ws01_distance_integration_tolerance.v1.json"
OUT = ROOT / "artifacts/science/background/RLL_WS01_ADAPTIVE_NUMERICAL_RECOVERY_RECEIPT_V2.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_policy():
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    source = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
    if policy.get("state") != "PREREGISTERED_EXECUTABLE_FAIL_CLOSED":
        raise ValueError("adaptive recovery policy is not preregistered")
    if policy.get("claim_allowed") is not False or source.get("claim_allowed") is not False:
        raise ValueError("claim boundary drift")
    if policy.get("source_contract") != str(SOURCE_PATH.relative_to(ROOT)):
        raise ValueError("source contract path mismatch")
    if source.get("state") != "PREREGISTERED_BEFORE_SUCCESSOR_EXECUTION":
        raise ValueError("source tolerance contract is not frozen")
    ladder = policy["resolution_ladder"]
    if not ladder or any(int(n) < 2 or int(n) % 2 for n in ladder):
        raise ValueError("resolution ladder must contain positive even step counts")
    if any(int(ladder[i + 1]) <= int(ladder[i]) for i in range(len(ladder) - 1)):
        raise ValueError("resolution ladder must be strictly increasing")
    if int(ladder[0]) != int(source["steps"]["fine"]):
        raise ValueError("adaptive ladder must begin at the frozen source fine resolution")
    if int(policy.get("reference_steps_multiplier", 0)) != 4:
        raise ValueError("reference resolution multiplier must remain preregistered at four")
    if int(source["steps"]["reference_trapezoid"]) != int(source["steps"]["fine"]) * 4:
        raise ValueError("source reference resolution does not match the preregistered multiplier")
    return policy, source


def trapezoid(fn, a, b, n):
    n = int(n)
    if n < 1:
        raise ValueError("trapezoid step count must be positive")
    h = (b - a) / n
    total = 0.5 * fn(a) + 0.5 * fn(b)
    for i in range(1, n):
        total += fn(a + i * h)
    return total * h


def distance_trapezoid_log1p(model, z, vector, n):
    xmax = math.log1p(float(z))
    fn = lambda xx: math.exp(xx) / math.sqrt(
        max(cosmology.e2(model, math.exp(xx) - 1.0, vector), 1.0e-300)
    )
    return cosmology.C_KMS / float(vector[0]) * trapezoid(fn, 0.0, xmax, n)


def tolerance_ok(candidate, reference, rtol, atol):
    return abs(candidate - reference) <= atol + rtol * abs(reference)


def _evaluate_level_with_source_omega_r(source, steps):
    cosmology.ORAD = float(source["omega_r"])
    rtol = float(source["tolerance"]["rtol"])
    atol = float(source["tolerance"]["atol_mpc"])
    ref_steps = int(steps) * 4
    coarse_steps = (
        int(source["steps"]["coarse"])
        if int(steps) == int(source["steps"]["fine"])
        else int(steps) // 2
    )
    rows, failures = [], []
    for label, vector in source["models"].items():
        model = "RLL" if label.startswith("RLL") else label
        for z in source["redshift_grid"]:
            coarse = cosmology.comoving_distance_mpc(
                model, z, vector, steps=coarse_steps, integration_mode="log1p")
            fine = cosmology.comoving_distance_mpc(
                model, z, vector, steps=int(steps), integration_mode="log1p")
            direct = cosmology.comoving_distance_mpc(
                model, z, vector, steps=int(steps), integration_mode="direct_z")
            reference = distance_trapezoid_log1p(model, z, vector, ref_steps)
            checks = {
                "fine_vs_trapezoid_reference": tolerance_ok(fine, reference, rtol, atol),
                "fine_vs_direct_z_simpson": tolerance_ok(fine, direct, rtol, atol),
                "coarse_vs_fine": tolerance_ok(coarse, fine, rtol, atol),
            }
            row = {
                "model": label, "z": float(z),
                "coarse_log1p_simpson_mpc": coarse,
                "fine_log1p_simpson_mpc": fine,
                "direct_z_simpson_mpc": direct,
                "log1p_trapezoid_reference_mpc": reference,
                "relative_fine_vs_trapezoid": abs(fine-reference)/max(abs(reference),1.0e-300),
                "relative_fine_vs_direct": abs(fine-direct)/max(abs(direct),1.0e-300),
                "relative_coarse_vs_fine": abs(coarse-fine)/max(abs(fine),1.0e-300),
                "checks": checks,
            }
            rows.append(row)
            if not all(checks.values()):
                failures.append({
                    "model": label,
                    "z": float(z),
                    "failed_checks": [key for key, passed in checks.items() if not passed],
                })
    return {
        "steps_fine":int(steps),"steps_coarse":coarse_steps,
        "steps_reference_trapezoid":ref_steps,"row_count":len(rows),
        "state":"PASS_PREREGISTERED_DISTANCE_TOLERANCE" if not failures else "FAIL_PREREGISTERED_DISTANCE_TOLERANCE",
        "max_relative_fine_vs_trapezoid":max(row["relative_fine_vs_trapezoid"] for row in rows),
        "max_relative_fine_vs_direct":max(row["relative_fine_vs_direct"] for row in rows),
        "max_relative_coarse_vs_fine":max(row["relative_coarse_vs_fine"] for row in rows),
        "failure_count":len(failures),"failures":failures,"rows":rows,
    }


def evaluate_level(source, steps):
    """Run a numerical rung while restoring the shared cosmology state."""
    original_orad = cosmology.ORAD
    try:
        return _evaluate_level_with_source_omega_r(source, steps)
    finally:
        cosmology.ORAD = original_orad



def summarize_level(result):
    """Keep every failing model/redshift/check in the compact rung receipt."""
    failures = result["failures"]
    failure_bytes = json.dumps(
        failures, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode("utf-8")
    return {
        key: result[key] for key in (
            "steps_fine", "steps_coarse", "steps_reference_trapezoid", "row_count", "state",
            "max_relative_fine_vs_trapezoid", "max_relative_fine_vs_direct",
            "max_relative_coarse_vs_fine", "failure_count"
        )
    } | {
        "failure_details": failures,
        "failure_details_sha256": hashlib.sha256(failure_bytes).hexdigest(),
    }


def build():
    policy, source = load_policy()
    levels, final = [], None
    for steps in policy["resolution_ladder"]:
        final = evaluate_level(source, int(steps))
        levels.append(summarize_level(final))
        if final["state"].startswith("PASS"):
            break
    passed = bool(final and final["state"].startswith("PASS"))
    return {
        "schema":"rll.ws01_adaptive_numerical_recovery_receipt.v2",
        "state":"PASS_ADAPTIVE_NUMERICAL_RECOVERY" if passed else "FAIL_ADAPTIVE_NUMERICAL_RECOVERY",
        "claim_allowed":False,"scientific_confirmation":False,
        "promotion_scope":"NUMERICAL_INTEGRATION_ONLY" if passed else "NONE",
        "adaptation_scope":"NUMERICAL_RESOLUTION_ONLY","parameter_fit_performed":False,
        "tolerance_changed":False,
        "data_model_parameter_vectors_redshift_grid_covariance_prior_policy_unchanged":True,
        "source_tolerance":source["tolerance"],
        "source_contract_sha256":sha256(SOURCE_PATH),
        "adaptive_policy_sha256":sha256(POLICY_PATH),
        "executor_sha256":sha256(Path(__file__)),
        "resolution_ladder":policy["resolution_ladder"],
        "levels_observed":levels,"final_level":final,
        "boundary":"Numerical integration recovery only; not validation of cosmological physics, perturbations, posterior inference, or scientific preference."
    }


def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args=parser.parse_args()
    receipt=build()
    if args.write:
        OUT.parent.mkdir(parents=True,exist_ok=True)
        OUT.write_text(json.dumps(receipt,ensure_ascii=False,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    print(json.dumps({"state":receipt["state"],"claim_allowed":receipt["claim_allowed"],
        "tolerance_changed":receipt["tolerance_changed"],
        "levels_observed":receipt["levels_observed"],
        "executor_sha256":receipt["executor_sha256"]},indent=2))
    return 0 if receipt["state"].startswith("PASS") else 2


if __name__=="__main__":
    raise SystemExit(main())
