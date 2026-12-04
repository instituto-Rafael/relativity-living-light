"""Adversarial crossmodal evidence gate tests. No clinical input data."""
from __future__ import annotations

import copy
import json
import os
import subprocess
import sys

import pytest

from tools import rll_crossmodal_gate as gate


@pytest.fixture()
def manifest():
    return json.loads(gate.DATA.read_text(encoding="utf-8"))


def test_public_intake_passes_only_structure(manifest):
    assert gate.validate(manifest) == {f"L{i}": 4 for i in range(1, 8)}
    assert manifest["claim_allowed"] is False


@pytest.mark.parametrize("field,value", [
    ("claim_allowed", True),
    ("lanes", []),
    ("seven_semantic_directions", []),
    ("hypotheses", []),
])
def test_malformed_or_promoted_top_level_fails(manifest, field, value):
    changed = copy.deepcopy(manifest)
    changed[field] = value
    with pytest.raises(ValueError, match="BLOCKED_CROSSMODAL_CONTRACT"):
        gate.validate(changed)


@pytest.mark.parametrize("field,value", [
    ("evidence_state", "PASS"),
    ("claim_state", "CLINICALLY_PROVEN"),
    ("prohibited_promotion", False),
    ("clinical_use", True),
    ("measurement", ""),
    ("falsifier", "  "),
    ("evidence_refs", []),
    ("lane", "L99"),
])
def test_rejects_missing_evidence_or_forbidden_promotion(manifest, field, value):
    altered = copy.deepcopy(manifest)
    altered["hypotheses"][0][field] = value
    with pytest.raises(ValueError, match="BLOCKED_CROSSMODAL_CONTRACT"):
        gate.validate(altered)


def test_rejects_duplicate_id_and_lane_imbalance(manifest):
    dup = copy.deepcopy(manifest)
    dup["hypotheses"][1]["id"] = dup["hypotheses"][0]["id"]
    with pytest.raises(ValueError, match="DUPLICATE_HYPOTHESIS_ID"):
        gate.validate(dup)
    balance = copy.deepcopy(manifest)
    balance["hypotheses"][0]["lane"] = "L2"
    with pytest.raises(ValueError, match="UNBALANCED_PARALLEL_LANES"):
        gate.validate(balance)


def test_python_optimized_mode_does_not_bypass_gate():
    env = dict(os.environ, PYTHONOPTIMIZE="1")
    script = (
        "from tools.rll_crossmodal_gate import validate,DATA;"
        "import json;"
        "x=json.loads(DATA.read_text(encoding='utf-8'));"
        "x['claim_allowed']=True;"
        "validate(x)"
    )
    run = subprocess.run(
        [sys.executable, "-O", "-c", script],
        cwd=gate.ROOT, env=env, capture_output=True, text=True,
        timeout=10, check=False,
    )
    assert run.returncode != 0
    assert "CLAIM_PROMOTION" in run.stderr


def test_rejects_governance_source_blob_drift(manifest):
    altered = copy.deepcopy(manifest)
    source = altered["governance_sources"][0]
    altered["governance_source_git_blobs"][source] = "0" * 40
    with pytest.raises(ValueError, match="GOVERNANCE_SOURCE_BLOB_DRIFT"):
        gate.validate(altered)


def test_rejects_absent_local_authority_not_as_zero(manifest):
    altered = copy.deepcopy(manifest)
    source = altered["governance_sources"][0]
    altered["governance_sources"][0] = "docs/not-a-real-governance-source.json"
    altered["governance_source_git_blobs"][
        "docs/not-a-real-governance-source.json"
    ] = altered["governance_source_git_blobs"].pop(source)
    with pytest.raises(ValueError, match="TOKEN_VAZIO_GOVERNANCE_SOURCE_MISSING"):
        gate.validate(altered)


def test_rejects_undocumented_cross_branch_source_promotion(manifest):
    altered = copy.deepcopy(manifest)
    altered["unresolved_governance_sources"][0]["state"] = "PASS"
    with pytest.raises(ValueError, match="INVALID_UNRESOLVED_SOURCE_PROVENANCE"):
        gate.validate(altered)


def test_rejects_unresolved_source_in_local_source_list(manifest):
    altered = copy.deepcopy(manifest)
    altered["unresolved_governance_sources"][0]["path"] = "AGENTS.md"
    with pytest.raises(ValueError, match="UNRESOLVED_SOURCE_MISCLASSIFIED"):
        gate.validate(altered)


def test_command_runs_negative_controls_and_no_clinical_promotion():
    run = subprocess.run(
        [sys.executable, "-m", "tools.rll_crossmodal_gate"],
        cwd=gate.ROOT, capture_output=True, text=True,
        timeout=10, check=False,
    )
    assert run.returncode == 0, run.stderr + run.stdout
    receipt = json.loads(run.stdout)
    assert receipt["status"] == "PASS_SCOPED_STRUCTURE"
    assert receipt["negative_tests_rejected"] == 4
    assert receipt["clinical_validation"] == "NOT_RUN"
    assert receipt["claim_allowed"] is False
    assert receipt["publication_effect"] == "NONE"
