from __future__ import annotations

import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "tools/validate_academic_correlation_package.py"


def test_academic_correlation_package_validator_passes_current_package() -> None:
    result = subprocess.run(
        [sys.executable, str(VALIDATOR)],
        cwd=ROOT,
        text=True,
        capture_output=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert "claim-bounded" in result.stdout

import copy
import pytest
from tools import validate_academic_correlation_package as validator


def test_legacy_pending_package_retains_compatibility():
    p = validator.load_yaml(validator.DEFAULT_PACKAGE)
    p.pop("review_protocol")
    validator.validate_package(p)


@pytest.mark.parametrize("key,value",[
    ("metric_names", []),
    ("metric_names", [""]),
    ("metric_names", ["TOKEN_VAZIO_METRIC"]),
    ("uncertainty_or_covariance_status", None),
    ("contradiction_check", ""),
    ("reproducibility_command", "  "),
    ("baseline_or_adversary", None),
    ("log_paths", []),
    ("log_paths", ["TOKEN_VAZIO_LOG"]),
    ("source_paths", []),
    ("artifact_paths", []),
])
def test_no_empty_evidence_promotion(key,value):
    p = validator.load_yaml(validator.DEFAULT_PACKAGE)
    p.pop("review_protocol")
    p.update(state="RELATIONAL_CONVERGENCE_CANDIDATE",metric_names=["score"],
             uncertainty_or_covariance_status="fixture",contradiction_check="fixture",
             reproducibility_command="fixture",baseline_or_adversary="fixture",
             log_paths=["results/relational_validation/logs/README.md"])
    validator.validate_package(p)  # positive metadata-only fixture
    p[key]=value
    with pytest.raises(SystemExit):
        validator.validate_package(p)


@pytest.mark.parametrize("mutation",["duplicate_vertex","bad_weight","missing_edge","nonadjacent_edge","invented_metric","claim","executed_without_receipt","duplicate_ref","lost_axis"])
def test_review_protocol_falsifiers(mutation):
    p = validator.load_yaml(validator.DEFAULT_PACKAGE)
    q = p["review_protocol"]
    validator.validate_package(p)
    if mutation=="duplicate_vertex": q["perspectives"][1]["vertex"]=q["perspectives"][0]["vertex"]
    elif mutation=="bad_weight": q["perspectives"][0]["weight_bp"]+=1
    elif mutation=="missing_edge": q["edges"].pop()
    elif mutation=="nonadjacent_edge": q["edges"][0]=["0000","1111"]
    elif mutation=="invented_metric": q["empirical_metrics"]["inversion_index"]=0
    elif mutation=="claim": q["claim_allowed"]=True
    elif mutation=="executed_without_receipt": q["perspectives"][0]["status"]="PASS"
    elif mutation=="duplicate_ref": q["reference_ids"].append(q["reference_ids"][0])
    elif mutation=="lost_axis": q["axes"].pop()
    with pytest.raises(SystemExit): validator.validate_package(p)


def test_absolute_path_rejected():
    p=validator.load_yaml(validator.DEFAULT_PACKAGE)
    p["source_paths"]=[str(validator.DEFAULT_PACKAGE)]
    with pytest.raises(SystemExit,match="escapes repository"):
        validator.validate_package(p)
