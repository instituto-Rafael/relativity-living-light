"""Exercise reported N through both pipelines without running a cosmology fit."""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from data.pipelines.structure_d import joint_real_likelihood as joint
from data.pipelines.structure_d import joint_real_likelihood_flat as flat


@pytest.mark.parametrize("pipeline", ["legacy", "flat"])
@pytest.mark.parametrize(
    "cmb_case,cmb_count",
    [("full", 3), ("diagonal", 2), ("null_covariance", 2),
     ("wrong_order", 2), ("missing_order", 2)],
)
def test_reported_n_matches_cmb_terms_used_by_likelihood(
    pipeline, cmb_case, cmb_count, monkeypatch,
):
    inputs = joint.load_joint_inputs()
    cmb = dict(inputs["cmb"])
    if cmb_case == "diagonal":
        cmb.pop("covariance")
        cmb.pop("parameter_order")
        cmb.pop("ob_h2_obs")
    elif cmb_case == "null_covariance":
        cmb["covariance"] = None
    elif cmb_case == "wrong_order":
        cmb["parameter_order"] = ["ob_h2", "R", "la"]
    elif cmb_case == "missing_order":
        cmb.pop("parameter_order")
    inputs["cmb"] = cmb
    monkeypatch.setattr(joint, "load_joint_inputs", lambda: inputs)

    module = joint if pipeline == "legacy" else flat
    bounds = joint.MODEL_BOUNDS if pipeline == "legacy" else flat.FLAT_MODEL_BOUNDS

    def fixture_fit(model, *_args, **_kwargs):
        vector = np.array([(lo + hi) / 2 for lo, hi in bounds[model]])
        # Deliberately synthetic components: this test verifies accounting only.
        return vector, {"Hz": 25.0, "DESI_DR2_BAO": 25.0,
                        "fsigma8": 25.0, "CMB_shift": 25.0, "total": 100.0}

    written = {}

    def capture_output(path, text):
        written[path.name] = text
        return {"path": str(path), "backup_path": "", "rollback_available": False}

    monkeypatch.setattr(module, "fit_model", fixture_fit)
    monkeypatch.setattr(joint, "_atomic_write_text", capture_output)
    # Isolate the scanner boundary; its missing legacy definition is a separate
    # runtime residual, not something this accounting-only fixture validates.
    monkeypatch.setattr(joint, "_run_evidence_scan", lambda *_: {"status": "TEST_STUB"}, raising=False)
    monkeypatch.setattr(joint, "growth_backend_benchmark_status", lambda **_: {
        "claim_allowed": False, "status": "TEST_STUB_NOT_A_BACKEND",
    })
    stem = "test_cmb_observation_count"
    runner = joint.run_joint_likelihood if pipeline == "legacy" else flat.run_joint_likelihood_flat
    payload = runner(output_stem=stem)
    expected_n = sum(len(inputs[key]) for key in ("hz", "desi", "fs8")) + cmb_count

    for row in payload["rows"]:
        k = row["k"]
        assert row["N"] == expected_n
        assert row["dof"] == expected_n - k
        assert row["AICc"] == pytest.approx(100.0 + 2 * k + 2 * k * (k + 1) / (expected_n - k - 1))
        assert row["BIC"] == pytest.approx(100.0 + k * math.log(expected_n))
    serialized = json.loads(written[f"{stem}.json"])
    assert {row["N"] for row in serialized["rows"]} == {expected_n}
    assert payload["claim_allowed"] is False
    assert not any(name.startswith("joint_real_likelihood.") for name in written)

    if pipeline == "legacy":
        expected_mode = "full_3x3_R_la_Ob_h2" if cmb_count == 3 else "diagonal_R_la_only"
        assert payload["cmb_covariance_policy"]["mode"] == expected_mode
        assert payload["covariance_claim_gates"]["cmb_mode"] == expected_mode
        assert payload["covariance_claim_gates"]["cmb_claim_allowed"] is (cmb_count == 3)
