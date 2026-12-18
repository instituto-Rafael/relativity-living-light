from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools/run_h0_rd_ablation_v1.py"
spec = importlib.util.spec_from_file_location("h0_rd_ablation", SCRIPT)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_matrix_has_exact_six_cells_and_valid_bounds():
    matrix = module.load_matrix()
    assert len(matrix["runs"]) == 6
    assert {row["H0_policy"] for row in matrix["runs"]} == {
        "broad_free",
        "planck_prior",
        "shoes_local_prior",
    }
    assert {row["rd_policy"] for row in matrix["runs"]} == {"fixed_for_all", "derived_for_all"}
    assert all(module.parse_h0_bounds(row["H0_bounds"]) == (50.0, 90.0) for row in matrix["runs"])


def test_planck_conditioning_is_not_called_independent_likelihood():
    matrix = module.load_matrix()
    planck = next(row for row in matrix["runs"] if row["H0_policy"] == "planck_prior")
    role = module.policy_role(planck)
    assert role["independent_external_likelihood"] is False
    assert role["information_criteria_authoritative"] is False
    assert "correlated" in role["role"]


def test_broad_policy_adds_no_h0_penalty():
    matrix = module.load_matrix()
    broad = next(row for row in matrix["runs"] if row["H0_policy"] == "broad_free")
    assert module.h0_penalty(50.0, broad) == 0.0
    assert module.h0_penalty(90.0, broad) == 0.0


def test_declared_gaussian_penalty_is_centered_on_mean():
    matrix = module.load_matrix()
    shoes = next(row for row in matrix["runs"] if row["H0_policy"] == "shoes_local_prior")
    mean = float(shoes["H0_prior_mean"])
    sigma = float(shoes["H0_prior_sigma"])
    assert module.h0_penalty(mean, shoes) == 0.0
    assert abs(module.h0_penalty(mean + sigma, shoes) - 1.0) < 1e-12


def test_fixed_rd_context_restores_original_function():
    original = module.joint.rd_drag_mpc
    with module.rd_policy_context("fixed_for_all", 147.78):
        assert module.joint.rd_drag_mpc(67.4, 0.315, 0.0224) == 147.78
    assert module.joint.rd_drag_mpc is original


# Opt-in successor: historical defaults and the shared optimizer are preserved.
import math
import numpy as np
import pytest
from types import SimpleNamespace


@pytest.mark.parametrize("model", module.joint.MODEL_ORDER)
def test_flat_successor_starts_and_exact_h0(model):
    for spec in module.load_matrix()["runs"]:
        selected = {**spec, "_flat_closure": True}
        bounds = module.model_bounds(model, selected)
        names = module.parameter_names(model, selected)
        assert "OL" not in names
        assert len(names) == len(module.joint.MODEL_PARAM_NAMES[model]) - 1
        assert module.model_bounds(model, spec)[0] == bounds[0]
        assert "OL" in module.parameter_names(model, spec)
        for vector in module.starts_for(model, selected):
            assert len(vector) == len(bounds)
            assert all(lo <= value <= hi for value, (lo, hi) in zip(vector, bounds))
            assert module.flat.e0_squared(model, vector) == pytest.approx(1.0, abs=1e-12)
            expanded = module.flat.expand_flat_vector(model, vector)
            fn, params, h0, *_ = module.joint._model_runtime(model, expanded)
            assert float(module.joint.hz_from_e2(0.0, fn, params)) == pytest.approx(h0, abs=1e-10)
        assert len(module.starts_for(model, spec)[0]) == len(names) + 1


@pytest.mark.parametrize("model", module.joint.MODEL_ORDER)
def test_flat_selected_fit_uses_derived_density_and_actual_h0(model, monkeypatch):
    def evaluator(model, vector, inputs):
        fn, params, h0, *_ = module.joint._model_runtime(model, vector)
        assert float(fn(0.0, *params)) == pytest.approx(1.0, abs=1e-12)
        return {"total": (float(h0) - 68.0)**2}

    def optimizer(fn, start, **kwargs):
        assert math.isfinite(fn(start))
        return SimpleNamespace(x=np.asarray(start), success=True, message="synthetic fixture", nit=0, nfev=1)

    monkeypatch.setattr(module.joint, "evaluate_components", evaluator)
    monkeypatch.setattr(module, "minimize", optimizer)
    for spec in module.load_matrix()["runs"]:
        selected = {**spec, "_flat_closure": True}
        with module.rd_policy_context(spec["rd_policy"], spec.get("rd_fixed_value_mpc")):
            result = module.fit_model(model, {}, selected, maxiter=1, ftol=1e-9)
        assert result["best_attempt_success"]
        assert "OL" not in result["parameters"]
        assert result["H_at_zero"] == pytest.approx(result["parameters"]["H0"], abs=1e-10)
        assert result["derived_Omega_Lambda"] > 0.0
        assert result["objective_total"] == pytest.approx(result["chi2_data"] + result["chi2_H0_conditioning"])


def test_flat_real_inputs_smoke():
    inputs = module.joint.load_joint_inputs()
    for spec in module.load_matrix()["runs"]:
        selected = {**spec, "_flat_closure": True}
        with module.rd_policy_context(spec["rd_policy"], spec.get("rd_fixed_value_mpc")):
            for model in module.joint.MODEL_ORDER:
                vector = module.starts_for(model, selected)[0]
                value, components = module.objective(model, vector, inputs, selected)
                assert math.isfinite(value)
                assert math.isfinite(components["total"])
                assert value == pytest.approx(components["total"] + components["H0_conditioning"])


def test_flat_output_namespace_and_existing_destinations(tmp_path, monkeypatch):
    monkeypatch.setattr(module, "ROOT", tmp_path)
    base = tmp_path / "artifacts/science/h0"
    output = base / "flat_successor/new.json"
    csv_dir = base / "flat_successor/new_csv"
    module._check_flat_output(output, csv_dir)
    with pytest.raises(ValueError):
        module._check_flat_output(base / "H0_RD_ABLATION_CURRENT.json", csv_dir)
    output.parent.mkdir(parents=True)
    output.write_text("historical", encoding="utf-8")
    with pytest.raises(ValueError):
        module._check_flat_output(output, csv_dir)
    assert output.read_text(encoding="utf-8") == "historical"
    csv_dir.mkdir()
    with pytest.raises(ValueError):
        module._check_flat_output(output.parent / "another.json", csv_dir)
