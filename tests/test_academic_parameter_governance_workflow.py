"""Ensure the academic governance workflow does not execute its scanners twice."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "academic-parameter-governance.yml"
WRAPPER = ROOT / "tools" / "run_rll_academic_claim_governance.py"


def test_workflow_runs_the_integrated_wrapper_once_without_duplicate_standalone_steps() -> None:
    document = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    steps = document["jobs"]["validate-academic-parameter-registry"]["steps"]
    names = [step["name"] for step in steps]

    assert names.count("Run integrated academic claim governance wrapper") == 1
    assert "Validate registry JSON and academic governance invariants" not in names
    assert "Scan current RLL model evidence table" not in names
    wrapper_step = next(
        step for step in steps
        if step["name"] == "Run integrated academic claim governance wrapper"
    )
    assert wrapper_step["run"] == (
        "python3 tools/run_rll_academic_claim_governance.py --no-write"
    )


def test_integrated_wrapper_owns_both_canonical_checks_and_no_write_mode() -> None:
    source = WRAPPER.read_text(encoding="utf-8")

    assert '"tools/validate_academic_parameter_registry.py"' in source
    assert '"tools/scan_rll_model_evidence.py"' in source
    assert 'if args.no_write:' in source
    assert 'scan_cmd.append("--no-write")' in source


def test_ablation_and_outcome_protocol_steps_remain_present() -> None:
    document = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    names = {step["name"] for step in document["jobs"]["validate-academic-parameter-registry"]["steps"]}

    assert "Validate H0/r_d ablation matrix generator" in names
    assert "Validate outcome action protocol for all possible statuses" in names
    assert "Finalize canonical real-data policy checksums" in names
