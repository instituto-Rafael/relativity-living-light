#!/usr/bin/env python3
"""Fail-closed execution of the preregistered G4 one-dimensional profiles."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import math
import re
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "data/contracts/rll_g4_profile_likelihood_identifiability.v1.json"
G4_CONTRACT = ROOT / "data/contracts/rll_g4_background_tournament.v1.json"
G4_EXECUTOR = ROOT / "tools/run_g4_background_tournament.py"
HEX40 = re.compile(r"^[0-9a-f]{40}$")
HEX64 = re.compile(r"^[0-9a-f]{64}$")
MODELS = ["LCDM", "wCDM", "CPL", "GEDE", "IDE_QrhoLambda", "RLL"]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def read_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected JSON object")
    return value


def import_g4():
    spec = importlib.util.spec_from_file_location("rll_g4_profile", G4_EXECUTOR)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot import canonical G4 executor")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def validate_contract(c: dict) -> None:
    if c.get("schema") != "rll.g4_profile_likelihood_identifiability.v1":
        raise ValueError("profile contract schema mismatch")
    if c.get("state") != "PREREGISTERED_EXECUTION_PENDING":
        raise ValueError("profile contract is not in preregistered state")
    if c.get("claim_allowed") is not False or c.get("scientific_confirmation") is not False:
        raise ValueError("profile contract claim boundary drift")
    if c.get("publication_effect") != "NONE":
        raise ValueError("profile contract publication boundary drift")
    frozen = c.get("frozen_execution", {})
    if (not str(frozen.get("optimizer", "")).startswith("L-BFGS-B")
            or frozen.get("seeds") != [11, 23, 37, 53, 71]
            or frozen.get("maxiter") != 250
            or not math.isclose(float(frozen.get("ftol", -1)), 1e-10, rel_tol=0, abs_tol=0)
            or frozen.get("integration_points") != 8192):
        raise ValueError("frozen optimizer policy differs from preregistration")
    expected = [
        ("RLL", "Omega_s0", [0, 0.25]),
        ("RLL", "omega_b_h2", [0.018, 0.026]),
        ("LCDM", "omega_b_h2", [0.018, 0.026]),
    ]
    observed = [(x.get("model"), x.get("parameter"), x.get("bounds")) for x in c.get("scope", {}).get("parameters", [])]
    if observed != expected:
        raise ValueError("profile parameter scope differs from preregistration")
    for item in c["scope"]["parameters"]:
        if "21-point" not in item.get("grid_policy", ""):
            raise ValueError("profile grid policy differs from preregistration")


def bind(c: dict, receipt: dict, receipt_bytes: bytes, source_commit: str) -> dict:
    validate_contract(c)
    if HEX40.fullmatch(source_commit) is None:
        raise ValueError("source commit must be a full SHA-1")
    if receipt.get("schema") != "rll.g4_background_tournament_receipt.v1":
        raise ValueError("G4 receipt schema mismatch")
    if receipt.get("state") != "PASS_LIMITED_G4_BACKGROUND_TOURNAMENT":
        raise ValueError("G4 receipt is not passing")
    if receipt.get("claim_allowed") is not False or receipt.get("scientific_confirmation") is not False:
        raise ValueError("G4 claim boundary drift")
    if receipt.get("negative_results_preserved") is not True:
        raise ValueError("G4 negative result history not preserved")
    if receipt.get("source_commit") != source_commit:
        raise ValueError("G4 source commit does not match workflow checkout")
    if receipt.get("method", {}).get("integration_points") != 8192:
        raise ValueError("G4 resolution differs from preregistered 8192")
    if [x.get("model") for x in receipt.get("rows", [])] != MODELS:
        raise ValueError("G4 six-model order mismatch")
    hashes = receipt.get("input_sha256")
    if not isinstance(hashes, dict):
        raise ValueError("G4 input hashes missing")
    required = [
        "data/real/Hz_data_real.csv",
        "data/real/cosmology/desi_dr2_bao_primary_points.csv",
        "data/real/desi_dr2_bao_covariance.csv",
        "data/real/cosmology/pantheon_plus/Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES.dat",
        "data/real/cosmology/pantheon_plus/Pantheon+_Data/4_DISTANCES_AND_COVAR/Pantheon+SH0ES_STAT+SYS.cov",
        "data/contracts/rll_g4_background_tournament.v1.json",
    ]
    if any(p not in hashes for p in required):
        raise ValueError("G4 receipt lacks one or more required input hashes")
    for rel, digest in hashes.items():
        path = ROOT / rel
        if HEX64.fullmatch(str(digest)) is None or not path.is_file() or sha256_file(path) != digest:
            raise ValueError(f"G4 source hash mismatch: {rel}")
    executor_hash = sha256_file(G4_EXECUTOR)
    if receipt.get("executor_sha256") != executor_hash:
        raise ValueError("G4 executor hash missing or mismatched")
    g4_contract_hash = sha256_file(G4_CONTRACT)
    if hashes.get(str(G4_CONTRACT.relative_to(ROOT))) != g4_contract_hash:
        raise ValueError("G4 contract hash mismatch")
    return {
        "schema": "rll.g4_profile_likelihood_execution_binding.v1",
        "profile_contract_sha256": sha256_file(CONTRACT),
        "g4_receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
        "canonical_g4_receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
        "source_commit": source_commit,
        "canonical_g4_source_commit": source_commit,
        "g4_executor_sha256": executor_hash,
        "g4_contract_sha256": g4_contract_hash,
        "g4_input_sha256": dict(hashes),
        "integration_points": 8192,
        "bound_before_profile_execution": True,
        "claim_allowed": False,
        "scientific_confirmation": False,
        "publication_effect": "NONE",
    }


def fit_fixed(g4, data, model: str, parameter: str, value: float, seed: int, index: int, frozen: dict) -> dict:
    names = tuple(g4.parameter_names(model))
    if parameter not in names:
        raise ValueError(f"{model}.{parameter} is not a G4 parameter")
    bounds = np.asarray(g4.bounds(model), dtype=float)
    fixed_index = names.index(parameter)
    low, high = bounds[fixed_index]
    if not math.isfinite(value) or value < low or value > high:
        raise ValueError("fixed coordinate outside original G4 bounds")
    free = np.asarray([i for i in range(len(names)) if i != fixed_index], dtype=int)
    if index == 0:
        start = np.asarray(g4.MODEL_SPEC[model]["canonical"], dtype=float).copy()
        start[fixed_index] = value
        strategy = "canonical_start_with_fixed_coordinate"
    else:
        rng = np.random.default_rng(seed)
        start = np.empty(len(names), dtype=float)
        for i, (lo, hi) in enumerate(bounds):
            start[i] = value if i == fixed_index else rng.uniform(lo, hi)
        strategy = "deterministic_seeded_uniform_free_parameters"

    def objective(x):
        full = np.empty(len(names), dtype=float)
        full[fixed_index] = value
        full[free] = np.asarray(x, dtype=float)
        f, grad = g4.objective_and_gradient(data, model, full)
        return float(f), np.asarray(grad, dtype=float)[free]

    res = minimize(
        objective, start[free], method="L-BFGS-B", jac=True,
        bounds=[tuple(bounds[i]) for i in free],
        options={
            "maxiter": int(frozen["maxiter"]),
            "ftol": float(frozen["ftol"]),
            "gtol": float(g4.OPTIMIZER_POLICY["gtol"]),
            "maxls": int(g4.OPTIMIZER_POLICY["maxls"]),
        },
    )
    full = np.empty(len(names), dtype=float)
    full[fixed_index] = value
    full[free] = np.asarray(res.x, dtype=float)
    comp = g4.profiled_components(data, model, full)
    chi2 = float(comp["total"])
    finite = math.isfinite(chi2) and chi2 < 1e29 and np.all(np.isfinite(full))
    success = bool(res.success and finite)
    return {
        "seed": int(seed),
        "start_strategy": strategy,
        "parameters": {name: float(x) for name, x in zip(names, full, strict=True)},
        "chi2": chi2,
        "chi2_Pantheon": float(comp["Pantheon"]),
        "chi2_CC": float(comp["CC"]),
        "chi2_DESI": float(comp["DESI"]),
        "M_B_profiled": float(comp["M_B"]),
        "success": success,
        "optimizer_success": bool(res.success),
        "optimizer_message": str(res.message),
        "iterations": int(getattr(res, "nit", -1)),
        "function_evaluations": int(getattr(res, "nfev", -1)),
        "gradient_evaluations": int(getattr(res, "njev", -1)),
        "boundary_hits": g4._boundary_hits(model, full),
    }


def execute_curve(g4, data, spec: dict, frozen: dict) -> dict:
    model, parameter = spec["model"], spec["parameter"]
    grid = np.linspace(float(spec["bounds"][0]), float(spec["bounds"][1]), 21)
    points = []
    for value in grid:
        runs = [fit_fixed(g4, data, model, parameter, float(value), int(seed), i, frozen)
                for i, seed in enumerate(frozen["seeds"])]
        failed = [r for r in runs if not r["success"]]
        if failed:
            raise RuntimeError(f"{model}.{parameter}={value}: {len(failed)} optimizer runs failed")
        best = min(runs, key=lambda r: r["chi2"])
        points.append({
            "fixed_value": float(value),
            "chi2": best["chi2"],
            "best_seed": best["seed"],
            "best_parameters": best["parameters"],
            "best_M_B_profiled": best["M_B_profiled"],
            "boundary_hits": best["boundary_hits"],
            "all_seed_runs": runs,
            "repeatability": {
                "seed_count": len(runs),
                "chi2_min": min(r["chi2"] for r in runs),
                "chi2_max": max(r["chi2"] for r in runs),
                "chi2_span": max(r["chi2"] for r in runs) - min(r["chi2"] for r in runs),
            },
        })
    minimum = min(p["chi2"] for p in points)
    for p in points:
        p["delta_chi2_profile_grid"] = p["chi2"] - minimum
        p["above_reference_1p00"] = p["delta_chi2_profile_grid"] >= 1.0
        p["above_reference_3p84"] = p["delta_chi2_profile_grid"] >= 3.84
    best_index = min(range(21), key=lambda i: points[i]["chi2"])
    step = float(grid[1] - grid[0])
    curvature = []
    for i in range(1, 20):
        d2 = (points[i-1]["chi2"] - 2.0*points[i]["chi2"] + points[i+1]["chi2"]) / (step*step)
        curvature.append({
            "index": i, "fixed_value": float(grid[i]),
            "second_derivative_chi2": float(d2),
            "interior": True, "positive_finite_curvature": bool(math.isfinite(d2) and d2 > 0),
        })
    return {
        "model": model, "parameter": parameter,
        "bounds": [float(grid[0]), float(grid[-1])],
        "grid_points": 21, "grid_values": [float(x) for x in grid],
        "points": points,
        "profile_minimum": {
            "index": best_index, "fixed_value": float(grid[best_index]),
            "chi2": minimum, "edge_minimum": best_index in (0, 20),
            "lower_endpoint": best_index == 0, "upper_endpoint": best_index == 20,
        },
        "local_curvature": curvature,
        "threshold_interpretation": "Delta chi-square 1.00/3.84 are descriptive only; not calibrated intervals near boundaries or under non-regularity.",
        "identifiability_limit": "One-dimensional conditional profile; correlated multidimensional degeneracies may remain.",
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--g4-receipt", type=Path, required=True)
    parser.add_argument("--source-commit", required=True)
    parser.add_argument("--binding-output", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        c = read_json(CONTRACT)
        receipt_bytes = args.g4_receipt.read_bytes()
        receipt = json.loads(receipt_bytes.decode("utf-8"))
        binding = bind(c, receipt, receipt_bytes, args.source_commit)
        g4 = import_g4()
        data = g4.load_data(integration_points=8192)
        start = time.perf_counter()
        profiles = [execute_curve(g4, data, item, c["frozen_execution"]) for item in c["scope"]["parameters"]]
        report = {
            "schema": "rll.g4_profile_likelihood_identifiability_receipt.v1",
            "state": "PASS_LIMITED_PROFILE_LIKELIHOOD_DIAGNOSTIC",
            "runtime_seconds": time.perf_counter() - start,
            "binding": binding,
            "profiles": profiles,
            "canonical_g4_summary": {
                "rows": receipt["rows"],
                "deltas_vs_LCDM": receipt.get("deltas_vs_LCDM", {}),
                "negative_results_preserved": True,
            },
            "negative_results_preserved": True,
            "claim_allowed": False,
            "scientific_confirmation": False,
            "publication_effect": "NONE",
            "interpretation_limits": c.get("interpretation_limits", []),
            "F_gap": [
                "One-dimensional profiles do not prove global multidimensional identifiability.",
                "Thresholds are descriptive, not calibrated confidence intervals near boundaries/non-regular cases.",
                "G8 perturbation/growth/CMB closure and G10 independent replication remain separate.",
            ],
        }
        args.binding_output.parent.mkdir(parents=True, exist_ok=True)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.binding_output.write_text(json.dumps(binding, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        report["binding"]["execution_binding_sha256"] = sha256_file(args.binding_output)
        args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")
        print(report["state"])
        print("profile_count=3")
        print("claim_allowed=false")
        return 0
    except Exception as exc:
        print(f"[rll] BLOCKED_G4_PROFILE_EXCEPTION: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
