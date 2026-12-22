#!/usr/bin/env python3
"""Independent QUADPACK cross-check for the frozen WS01 distance candidate.

The reference quadrature is independent of the project's Simpson/trapezoid
integrators, but intentionally reuses the project's E2 model kernel.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import warnings
from pathlib import Path

from scipy import __version__ as SCIPY_VERSION
from scipy.integrate import IntegrationWarning, quad

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rx import cosmology  # noqa: E402

POLICY_PATH = ROOT / "data/contracts/rll_ws01_independent_quad_crosscheck.v1.json"
SOURCE_PATH = ROOT / "data/contracts/rll_ws01_distance_integration_tolerance.v1.json"
ADAPTIVE_POLICY_PATH = ROOT / "data/contracts/rll_ws01_adaptive_numerical_recovery.v1.json"
ADAPTIVE_RECEIPT_PATH = ROOT / "artifacts/science/background/RLL_WS01_ADAPTIVE_NUMERICAL_RECOVERY_RECEIPT_V2.json"
OUT = ROOT / "artifacts/science/background/RLL_WS01_INDEPENDENT_QUAD_CROSSCHECK_RECEIPT_V1.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def tolerance_ok(candidate: float, reference: float, rtol: float, atol: float) -> bool:
    return abs(candidate - reference) <= atol + rtol * abs(reference)


def load_contracts():
    policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    source = json.loads(SOURCE_PATH.read_text(encoding="utf-8"))
    adaptive_policy = json.loads(ADAPTIVE_POLICY_PATH.read_text(encoding="utf-8"))

    if policy.get("state") != "PREREGISTERED_BEFORE_INDEPENDENT_QUAD_EXECUTION":
        raise ValueError("independent quadrature contract is not preregistered")
    if policy.get("claim_allowed") is not False or policy.get("scientific_confirmation") is not False:
        raise ValueError("independent quadrature claim boundary drift")
    if source.get("claim_allowed") is not False:
        raise ValueError("source WS01 claim boundary drift")
    if policy.get("source_contract") != str(SOURCE_PATH.relative_to(ROOT)):
        raise ValueError("source contract path mismatch")
    if policy.get("adaptive_recovery_contract") != str(ADAPTIVE_POLICY_PATH.relative_to(ROOT)):
        raise ValueError("adaptive recovery contract path mismatch")
    if SCIPY_VERSION != policy["reference"]["scipy_version"]:
        raise ValueError(
            "SciPy version mismatch: expected %s, found %s"
            % (policy["reference"]["scipy_version"], SCIPY_VERSION)
        )
    if policy["acceptance"]["row_count"] != len(source["models"]) * len(source["redshift_grid"]):
        raise ValueError("frozen WS01 row-count contract mismatch")
    if policy["candidate"]["resolution_steps"] not in adaptive_policy["resolution_ladder"]:
        raise ValueError("candidate resolution is not in the frozen adaptive ladder")
    if policy["candidate"]["resolution_steps"] != 8192:
        raise ValueError("candidate resolution changed after preregistration")
    if policy["reference"]["implementation"] != "scipy.integrate.quad":
        raise ValueError("reference implementation changed")
    if policy["reference"]["coordinate"] != "direct_redshift_z":
        raise ValueError("reference coordinate changed")
    if source["tolerance"] != {
        "formula": "abs(candidate-reference) <= atol_mpc + rtol*abs(reference)",
        "rtol": 1e-6,
        "atol_mpc": 0.001,
        "applies_to": ["comoving_distance_mpc"],
    }:
        raise ValueError("frozen source tolerance changed")
    return policy, source


def scipy_quad_direct_distance(model: str, z: float, vector: list[float], reference: dict):
    """Integrate in direct z with QUADPACK, independent of project quadrature."""
    h0 = float(vector[0])
    if not math.isfinite(h0) or h0 <= 0.0:
        raise ValueError("invalid H0 in frozen parameter vector")

    def integrand(zz: float) -> float:
        e2 = float(cosmology.e2(model, zz, vector))
        if not math.isfinite(e2) or e2 <= 0.0:
            raise ArithmeticError("non-finite or non-positive E(z)^2 at z=%r" % zz)
        return 1.0 / math.sqrt(e2)

    with warnings.catch_warnings():
        warnings.simplefilter("error", IntegrationWarning)
        result = quad(
            integrand,
            0.0,
            float(z),
            epsabs=float(reference["epsabs_integral"]),
            epsrel=float(reference["epsrel_integral"]),
            limit=int(reference["limit"]),
            full_output=True,
        )

    # With full_output=True, QUADPACK returns a fourth message element if it
    # could not satisfy its requested error controls. Treat that as failure.
    if len(result) != 3:
        message = result[3] if len(result) > 3 else "unexpected QUADPACK result"
        raise RuntimeError("QUADPACK did not converge: %s" % message)

    integral, estimated_error, info = result
    scale = cosmology.C_KMS / h0
    distance = scale * float(integral)
    error_mpc = scale * float(estimated_error)
    if not math.isfinite(distance) or not math.isfinite(error_mpc):
        raise ArithmeticError("QUADPACK produced a non-finite distance or error estimate")
    return distance, error_mpc, int(info["neval"]), int(info["last"])


def validate_adaptive_receipt(policy: dict, source: dict, receipt: dict):
    if receipt.get("state") != "PASS_ADAPTIVE_NUMERICAL_RECOVERY":
        raise ValueError("WS01 adaptive recovery receipt is not PASS")
    if receipt.get("claim_allowed") is not False or receipt.get("scientific_confirmation") is not False:
        raise ValueError("WS01 adaptive receipt claim boundary drift")
    if receipt.get("tolerance_changed") is not False:
        raise ValueError("WS01 adaptive receipt reports a changed tolerance")
    if receipt.get("source_tolerance") != source["tolerance"]:
        raise ValueError("WS01 adaptive receipt tolerance differs from source contract")
    if receipt.get("source_contract_sha256") != sha256(SOURCE_PATH):
        raise ValueError("WS01 adaptive receipt is not bound to the current source contract")

    final = receipt.get("final_level")
    if not isinstance(final, dict) or final.get("state") != "PASS_PREREGISTERED_DISTANCE_TOLERANCE":
        raise ValueError("WS01 adaptive final rung is not PASS")
    if int(final.get("steps_fine", -1)) != int(policy["candidate"]["resolution_steps"]):
        raise ValueError("adaptive candidate resolution differs from independent contract")
    if int(final.get("row_count", -1)) != int(policy["acceptance"]["row_count"]):
        raise ValueError("adaptive candidate row count mismatch")
    rows = final.get("rows")
    if not isinstance(rows, list) or len(rows) != int(policy["acceptance"]["row_count"]):
        raise ValueError("adaptive candidate rows are missing or incomplete")

    expected_pairs = [
        (label, float(z))
        for label in source["models"]
        for z in source["redshift_grid"]
    ]
    actual_pairs = [(row.get("model"), float(row.get("z", float("nan")))) for row in rows]
    if actual_pairs != expected_pairs:
        raise ValueError("adaptive candidate model/redshift sequence differs from frozen source")
    for row in rows:
        value = row.get("fine_log1p_simpson_mpc")
        if value is None or not math.isfinite(float(value)):
            raise ValueError("adaptive candidate contains a non-finite distance")
    return rows


def evaluate(policy: dict, source: dict, adaptive_receipt: dict):
    candidate_rows = validate_adaptive_receipt(policy, source, adaptive_receipt)
    rtol = float(source["tolerance"]["rtol"])
    atol = float(source["tolerance"]["atol_mpc"])
    reference_policy = policy["reference"]
    output_rows = []
    failures = []

    original_orad = cosmology.ORAD
    try:
        cosmology.ORAD = float(source["omega_r"])
        for candidate in candidate_rows:
            label = candidate["model"]
            model = "RLL" if label.startswith("RLL") else label
            vector = source["models"][label]
            z = float(candidate["z"])
            candidate_distance = float(candidate["fine_log1p_simpson_mpc"])
            try:
                reference_distance, error_mpc, neval, subintervals = scipy_quad_direct_distance(
                    model, z, vector, reference_policy
                )
                delta = abs(candidate_distance - reference_distance)
                relative = delta / max(abs(reference_distance), 1.0e-300)
                passed = tolerance_ok(candidate_distance, reference_distance, rtol, atol)
                row = {
                    "model": label,
                    "z": z,
                    "candidate_method": "log1p_simpson",
                    "candidate_steps": int(policy["candidate"]["resolution_steps"]),
                    "candidate_distance_mpc": candidate_distance,
                    "reference_method": "scipy.integrate.quad",
                    "reference_distance_mpc": reference_distance,
                    "reference_error_estimate_mpc": error_mpc,
                    "absolute_difference_mpc": delta,
                    "relative_difference": relative,
                    "quad_neval": neval,
                    "quad_subintervals": subintervals,
                    "passed": passed,
                }
                output_rows.append(row)
                if not passed:
                    failures.append({
                        "model": label,
                        "z": z,
                        "failed_check": "log1p_simpson_vs_scipy_quad",
                        "absolute_difference_mpc": delta,
                        "relative_difference": relative,
                    })
            except Exception as exc:  # Preserve row-level reference failures.
                output_rows.append({
                    "model": label,
                    "z": z,
                    "candidate_distance_mpc": candidate_distance,
                    "reference_method": "scipy.integrate.quad",
                    "passed": False,
                    "error": "%s: %s" % (type(exc).__name__, str(exc)),
                })
                failures.append({
                    "model": label,
                    "z": z,
                    "failed_check": "scipy_quad_execution",
                    "error": "%s: %s" % (type(exc).__name__, str(exc)),
                })
    finally:
        cosmology.ORAD = original_orad

    errors = [row["relative_difference"] for row in output_rows if "relative_difference" in row]
    absolute = [row["absolute_difference_mpc"] for row in output_rows if "absolute_difference_mpc" in row]
    quad_errors = [row["reference_error_estimate_mpc"] for row in output_rows if "reference_error_estimate_mpc" in row]
    passed = len(output_rows) == len(candidate_rows) and not failures
    return {
        "schema": "rll.ws01.independent_quad_crosscheck_receipt.v1",
        "state": "PASS_INDEPENDENT_QUAD_CROSSCHECK" if passed else "FAIL_INDEPENDENT_QUAD_CROSSCHECK",
        "claim_allowed": False,
        "scientific_confirmation": False,
        "promotion_scope": "INDEPENDENT_QUADRATURE_ONLY" if passed else "NONE",
        "candidate_resolution_steps": int(policy["candidate"]["resolution_steps"]),
        "row_count": len(output_rows),
        "expected_row_count": int(policy["acceptance"]["row_count"]),
        "tolerance": source["tolerance"],
        "tolerance_changed": False,
        "scipy_version": SCIPY_VERSION,
        "reference_algorithm": reference_policy["algorithm"],
        "reference_coordinate": reference_policy["coordinate"],
        "max_relative_difference": max(errors) if errors else None,
        "max_absolute_difference_mpc": max(absolute) if absolute else None,
        "max_quad_error_estimate_mpc": max(quad_errors) if quad_errors else None,
        "failure_count": len(failures),
        "failures": failures,
        "rows": output_rows,
        "boundary": (
            "Independent quadrature algorithm only: the reference uses QUADPACK "
            "but reuses the project E2 cosmology kernel. No physical-model, "
            "likelihood, posterior, CLASS/CAMB, or scientific-confirmation claim."
        ),
    }


def build():
    policy, source = load_contracts()
    adaptive_receipt = json.loads(ADAPTIVE_RECEIPT_PATH.read_text(encoding="utf-8"))
    result = evaluate(policy, source, adaptive_receipt)
    result.update({
        "policy_sha256": sha256(POLICY_PATH),
        "source_contract_sha256": sha256(SOURCE_PATH),
        "adaptive_policy_sha256": sha256(ADAPTIVE_POLICY_PATH),
        "adaptive_receipt_sha256": sha256(ADAPTIVE_RECEIPT_PATH),
        "executor_sha256": sha256(Path(__file__)),
    })
    return result


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    receipt = build()
    if args.write:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(
            json.dumps(receipt, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
    print(json.dumps({
        "state": receipt["state"],
        "row_count": receipt["row_count"],
        "max_relative_difference": receipt["max_relative_difference"],
        "max_absolute_difference_mpc": receipt["max_absolute_difference_mpc"],
        "max_quad_error_estimate_mpc": receipt["max_quad_error_estimate_mpc"],
        "failure_count": receipt["failure_count"],
        "claim_allowed": receipt["claim_allowed"],
        "executor_sha256": receipt["executor_sha256"],
    }, indent=2))
    return 0 if receipt["state"].startswith("PASS") else 2


if __name__ == "__main__":
    raise SystemExit(main())
