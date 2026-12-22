import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools/run_g4_profile_likelihood_identifiability.py"
spec = importlib.util.spec_from_file_location("rll_g4_profile_identifiability", MODULE_PATH)
profile = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = profile
assert spec.loader is not None
spec.loader.exec_module(profile)


def fake_g4():
    names = ("x", "y")
    box = ((0.0, 2.0), (-3.0, 3.0))

    def objective(data, model, values):
        x, y = map(float, values)
        value = (x - 1.25) ** 2 + (y - 0.5) ** 2
        return value, np.array([2 * (x - 1.25), 2 * (y - 0.5)])

    def components(data, model, values):
        x, y = map(float, values)
        value = (x - 1.25) ** 2 + (y - 0.5) ** 2
        return {"total": value, "Pantheon": value, "CC": 0.0, "DESI": 0.0, "M_B": 0.0}

    def boundary(model, values):
        out = []
        for name, value, (low, high) in zip(names, values, box, strict=True):
            if abs(value - low) < 1e-7 or abs(value - high) < 1e-7:
                out.append(name)
        return out

    return SimpleNamespace(
        parameter_names=lambda model: names,
        bounds=lambda model: box,
        MODEL_SPEC={"M": {"canonical": (1.0, 0.0)}},
        OPTIMIZER_POLICY={"gtol": 1e-9, "maxls": 30},
        objective_and_gradient=objective,
        profiled_components=components,
        _boundary_hits=boundary,
    )


def test_preregistered_contract_is_immutable_and_exactly_scoped():
    contract = profile.read_json(profile.CONTRACT)
    profile.validate_contract(contract)
    assert contract["claim_allowed"] is False
    assert contract["scientific_confirmation"] is False
    assert len(contract["scope"]["parameters"]) == 3


def test_fixed_grid_has_21_points_and_includes_both_endpoints():
    item = profile.read_json(profile.CONTRACT)["scope"]["parameters"][0]
    grid = np.linspace(item["bounds"][0], item["bounds"][1], 21)
    assert len(grid) == 21 and grid[0] == 0 and grid[-1] == 0.25


def test_fixed_coordinate_is_held_while_nuisance_is_optimized():
    result = profile.fit_fixed(
        fake_g4(), None, "M", "x", 0.75, 11, 0,
        {"maxiter": 250, "ftol": 1e-10, "seeds": [11, 23, 37, 53, 71]},
    )
    assert result["success"] is True
    assert result["parameters"]["x"] == 0.75
    assert result["parameters"]["y"] == pytest.approx(0.5, abs=1e-6)
    assert result["chi2"] == pytest.approx(0.25, abs=1e-8)


def test_seeded_free_parameter_starts_are_deterministic():
    args = (fake_g4(), None, "M", "x", 0.75, 23, 1,
            {"maxiter": 250, "ftol": 1e-10, "seeds": [11, 23, 37, 53, 71]})
    first = profile.fit_fixed(*args)
    second = profile.fit_fixed(*args)
    assert first["parameters"] == second["parameters"]


def test_curve_refuses_any_failed_seed_run():
    item = {"model": "M", "parameter": "x", "bounds": [0.0, 0.25]}
    contract = {"frozen_execution": {"maxiter": 250, "ftol": 1e-10, "seeds": [11, 23, 37, 53, 71]}}
    g4 = fake_g4()
    original = profile.fit_fixed

    def failing(*args, **kwargs):
        result = original(*args, **kwargs)
        result["success"] = False
        return result

    profile.fit_fixed = failing
    try:
        with pytest.raises(RuntimeError, match="optimizer runs failed"):
            profile.execute_curve(g4, None, item, contract["frozen_execution"])
    finally:
        profile.fit_fixed = original


def test_frozen_optimizer_description_matches_preregistered_contract():
    contract = profile.read_json(profile.CONTRACT)
    profile.validate_contract(contract)
    assert contract["frozen_execution"]["optimizer"] == "L-BFGS-B from existing G4 implementation"
