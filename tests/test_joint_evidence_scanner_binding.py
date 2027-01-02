"""End-to-end runner tests for the legacy evidence-scanner binding.

These tests deliberately do NOT monkeypatch ``joint._run_evidence_scan``. They
exercise the real ``tools/scan_rll_model_evidence.py`` code path on synthetic
fit-model fixtures and isolated temporary output directories.
"""

from __future__ import annotations

import csv
import json
import shutil
import tempfile
from pathlib import Path

import numpy as np
import pytest

from data.pipelines.structure_d import joint_real_likelihood as joint


@pytest.fixture
def results_dir():
    """Isolated results directory inside BASE_DIR/results (auto-cleaned)."""
    root = Path(tempfile.mkdtemp(prefix=".tmp_scan_binding_", dir=str(joint.BASE_DIR / "results")))
    try:
        yield root / "structure_d"
    finally:
        shutil.rmtree(root, ignore_errors=True)


def _install_fixture_runner(monkeypatch: pytest.MonkeyPatch, results_dir: Path) -> None:
    """Run runner plumbing deterministically without a cosmological fit."""
    monkeypatch.setattr(joint, "RESULTS", results_dir)

    chi2_by_model = {
        joint.MODEL_LCDM: 100.0,
        joint.MODEL_WCDM: 105.0,
        joint.MODEL_CPL: 80.0,
        joint.MODEL_RLL: 120.0,
    }

    def fixture_fit(model, *_args, **_kwargs):
        bounds = joint.MODEL_BOUNDS[model]
        vector = np.array([(lo + hi) / 2 for lo, hi in bounds], dtype=float)
        if model == joint.MODEL_RLL:
            vector[3] = 0.0  # Os0 collapse at bounds; makes local flag explicit.
        chi2 = chi2_by_model[model]
        components = {
            "Hz": chi2 * 0.2,
            "DESI_DR2_BAO": chi2 * 0.2,
            "fsigma8": chi2 * 0.3,
            "CMB_shift": chi2 * 0.3,
            "total": chi2,
        }
        return vector, components

    monkeypatch.setattr(joint, "fit_model", fixture_fit)
    monkeypatch.setattr(
        joint,
        "growth_backend_benchmark_status",
        lambda **_: {
            "claim_allowed": False,
            "status": "TEST_STUB_NOT_A_BACKEND",
            "available_backends": [],
            "checked_backends": ["camb", "classy"],
        },
    )


def _assert_csv_json_consistent(results_dir: Path, stem: str) -> tuple[dict, dict]:
    csv_path = results_dir / f"{stem}.csv"
    json_path = results_dir / f"{stem}.json"
    manifest_path = results_dir / f"{stem}_covariance_manifest.json"
    assert csv_path.is_file(), "CSV was not written"
    assert json_path.is_file(), "JSON was not written alongside CSV (partial orphan prevented)"
    assert manifest_path.is_file(), "Covariance manifest was not written alongside CSV/JSON"
    with csv_path.open(encoding="utf-8") as fh:
        rows_csv = list(csv.DictReader(fh))
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert len(rows_csv) == len(payload["rows"]) == 4
    assert {int(r["N"]) for r in rows_csv} == {row["N"] for row in payload["rows"]}
    assert payload["claim_allowed"] is False
    return payload, json.loads(manifest_path.read_text(encoding="utf-8"))


def test_module_exposes_real_callable_scanner_binding() -> None:
    assert callable(getattr(joint, "_run_evidence_scan", None))
    assert isinstance(getattr(joint, "_SCANNER_PATH", None), Path)
    assert joint._SCANNER_PATH.is_file()
    for rel in ("results/audit/rll_model_evidence_scan.json", "results/audit/rll_model_evidence_scan.md"):
        assert rel in joint.TEXTUAL_OUTPUTS


def test_canonical_runner_executes_real_scanner_end_to_end(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fixture_runner(monkeypatch, results_dir)
    payload = joint.run_joint_likelihood(output_stem=joint._CANONICAL_STEM)
    disk, manifest = _assert_csv_json_consistent(results_dir, joint._CANONICAL_STEM)

    summary = payload["evidence_scan"]
    assert summary == disk["evidence_scan"]
    assert summary["claim_status"] == "CLAIM_BLOCKED"
    assert summary["best_by_BIC"] == joint.MODEL_CPL
    assert summary["best_by_AICc"] == joint.MODEL_CPL
    assert summary["missing_required_model_classes"] == []
    assert summary["delta_AICc_rll_minus_cpl"] is not None
    assert summary["delta_AICc_rll_minus_cpl"] > 0
    assert "RLL authorial amplitude Os0 collapsed to zero" in summary["rll_local_flags"]

    scan_json = results_dir.parent / "audit" / "rll_model_evidence_scan.json"
    scan_md = results_dir.parent / "audit" / "rll_model_evidence_scan.md"
    assert scan_json.is_file() and scan_md.is_file()
    scan_disk = json.loads(scan_json.read_text(encoding="utf-8"))
    assert scan_disk["row_count"] == 4
    assert scan_disk["claim_status"] == summary["claim_status"]
    assert all(ms["dof_consistent"] is True for ms in scan_disk["model_scans"])
    assert len(payload["outputs"]) == 5
    assert manifest["failsafe"]["atomic_write"] is True


def test_direct_two_arg_call_preserves_legacy_contract(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fixture_runner(monkeypatch, results_dir)
    payload = joint.run_joint_likelihood(output_stem="fixture_csv_source")
    csv_path = results_dir / "fixture_csv_source.csv"
    assert csv_path.is_file() and payload["claim_allowed"] is False

    out_json = results_dir.parent / "direct_scan.json"
    out_md = results_dir.parent / "direct_scan.md"
    monkeypatch.setattr(joint, "_SCAN_JSON_OUT", out_json)
    monkeypatch.setattr(joint, "_SCAN_MD_OUT", out_md)
    summary = joint._run_evidence_scan(csv_path, joint.PARAMETER_REGISTRY_PATH)

    expected_keys = {
        "claim_status", "claim_summary", "best_by_AICc", "best_by_BIC",
        "H0_all_equal", "blocking_reasons", "warnings",
        "missing_required_model_classes", "delta_AICc_rll_minus_cpl",
        "delta_BIC_rll_minus_cpl", "rll_local_flags", "scan_json", "scan_md",
    }
    assert expected_keys <= set(summary)
    assert summary["scan_json"] == str(out_json) or summary["scan_json"].endswith(out_json.name)
    assert summary["scan_md"] == str(out_md) or summary["scan_md"].endswith(out_md.name)
    assert out_json.is_file() and out_md.is_file()


def test_noncanonical_output_stem_never_clobbers_canonical_scan(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fixture_runner(monkeypatch, results_dir)
    audit_dir = results_dir.parent / "audit"
    audit_dir.mkdir(parents=True, exist_ok=True)
    canon_json = audit_dir / "rll_model_evidence_scan.json"
    canon_md = audit_dir / "rll_model_evidence_scan.md"
    canon_json.write_text('{"KEEP_ME": "canonical_json"}\n', encoding="utf-8")
    canon_md.write_text("CANONICAL_SENTINEL_MD\n", encoding="utf-8")

    stem = "joint_real_likelihood_seed_99_maxiter_3"
    payload = joint.run_joint_likelihood(output_stem=stem)
    _assert_csv_json_consistent(results_dir, stem)

    assert canon_json.read_text(encoding="utf-8") == '{"KEEP_ME": "canonical_json"}\n'
    assert canon_md.read_text(encoding="utf-8") == "CANONICAL_SENTINEL_MD\n"
    stem_json = audit_dir / f"{stem}_evidence_scan.json"
    stem_md = audit_dir / f"{stem}_evidence_scan.md"
    assert stem_json.is_file() and stem_md.is_file()
    assert payload["evidence_scan"]["claim_status"] == "CLAIM_BLOCKED"
    assert len(payload["outputs"]) == 3


def test_missing_scanner_returns_token_vazio_without_orphan_csv(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fixture_runner(monkeypatch, results_dir)
    monkeypatch.setattr(joint, "_SCANNER_PATH", results_dir.parent / "does_not_exist_scanner.py")

    payload = joint.run_joint_likelihood(output_stem=joint._CANONICAL_STEM)
    disk, _ = _assert_csv_json_consistent(results_dir, joint._CANONICAL_STEM)
    summary = disk["evidence_scan"]
    assert summary == payload["evidence_scan"]
    assert summary["claim_status"] == "TOKEN_VAZIO"
    assert "Scanner not found" in summary["claim_summary"]
    for key in ("missing_required_model_classes", "delta_AICc_rll_minus_cpl", "rll_local_flags"):
        assert key in summary
    assert len(payload["outputs"]) == 3
    assert all("rll_model_evidence_scan." not in entry["path"] for entry in payload["outputs"])


def test_scanner_exception_is_contained_and_consistent(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fixture_runner(monkeypatch, results_dir)
    broken = results_dir.parent / "broken_scanner.py"
    broken.write_text('def scan(*args, **kwargs):\n    raise RuntimeError("simulated_scanner_boom")\n', encoding="utf-8")
    monkeypatch.setattr(joint, "_SCANNER_PATH", broken)

    payload = joint.run_joint_likelihood(output_stem=joint._CANONICAL_STEM)
    disk, _ = _assert_csv_json_consistent(results_dir, joint._CANONICAL_STEM)
    summary = disk["evidence_scan"]
    assert summary["claim_status"] == "TOKEN_VAZIO"
    assert "simulated_scanner_boom" in summary["claim_summary"]
    assert summary == payload["evidence_scan"]


def test_real_scanner_blocks_dof_mismatch_negative_control(results_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _install_fixture_runner(monkeypatch, results_dir)
    joint.run_joint_likelihood(output_stem="dof_source_fixture")
    csv_path = results_dir / "dof_source_fixture.csv"
    text = csv_path.read_text(encoding="utf-8")
    lines = text.splitlines()
    header = lines[0].split(",")
    dof_idx = header.index("dof")
    parts = lines[1].split(",")
    parts[dof_idx] = str(int(parts[dof_idx]) + 1)
    lines[1] = ",".join(parts)
    bad_csv = results_dir.parent / "corrupted_dof.csv"
    bad_csv.write_text("\n".join(lines) + "\n", encoding="utf-8")

    out_json = results_dir.parent / "dof_scan.json"
    out_md = results_dir.parent / "dof_scan.md"
    summary = joint._run_evidence_scan(csv_path=bad_csv, registry_path=joint.PARAMETER_REGISTRY_PATH,
                                      scan_json_out=out_json, scan_md_out=out_md)
    assert summary["claim_status"] == "CLAIM_BLOCKED"
    assert "at least one model row has inconsistent N-k-dof" in summary["blocking_reasons"]
    assert out_json.is_file() and out_md.is_file()
