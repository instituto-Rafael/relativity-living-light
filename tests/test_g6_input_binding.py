import copy
import hashlib
import json
from pathlib import Path
import pytest
from tools import run_g6_canonical_inference as g6


def manifest():
    return {"state": "READY_G5_CANONICAL_BACKGROUND_LIKELIHOOD",
            "claim_allowed": False, "scientific_confirmation": False,
            "negative_results_preserved": True, "publication_effect": "NONE",
            "g4_receipt_path": "old/g4.json", "parameter_registry": {"a": [0, 1]},
            "nuisance_registry": {"MB": "profiled"}, "input_sha256": {},
            "scope": "background", "best_fit_summary": {"RLL": {"chi2": 2}},
            "deltas_vs_LCDM": {"RLL": 0}}


def test_binding_allows_receipt_relocation():
    expected = manifest()
    actual = copy.deepcopy(expected)
    actual["g4_receipt_path"] = "new/g4.json"
    g6._validate_g5_binding(actual, expected)


@pytest.mark.parametrize("key,value", [("parameter_registry", {}), ("nuisance_registry", {}),
    ("best_fit_summary", {}), ("deltas_vs_LCDM", {}), ("negative_results_preserved", 1),
    ("scientific_confirmation", 0), ("publication_effect", "PUBLISH"), ("scope", "other"),
    ("claim_allowed", True), ("g4_receipt_path", "")])
def test_binding_rejects_changed_fields(key, value):
    expected = manifest()
    actual = copy.deepcopy(expected)
    actual[key] = value
    with pytest.raises(RuntimeError):
        g6._validate_g5_binding(actual, expected)


@pytest.mark.parametrize("extra", [False, True])
def test_binding_rejects_field_set_drift(extra):
    expected = manifest()
    actual = copy.deepcopy(expected)
    if extra:
        actual["unexpected"] = 1
    else:
        del actual["nuisance_registry"]
    with pytest.raises(RuntimeError):
        g6._validate_g5_binding(actual, expected)


def test_input_bytes_and_coverage(tmp_path):
    path = tmp_path / "data.bin"
    path.write_bytes(b"original")
    m = {"input_sha256": {"data.bin": hashlib.sha256(b"original").hexdigest()}}
    g6._verify_g5_inputs(m, tmp_path, [path])
    path.write_bytes(b"changed")
    with pytest.raises(RuntimeError, match="byte mismatch"):
        g6._verify_g5_inputs(m, tmp_path, [path])
    path.write_bytes(b"original")
    for bad in ({}, {"data.bin": "x"}, {**m["input_sha256"], "extra": "0"*64}):
        with pytest.raises(RuntimeError):
            g6._verify_g5_inputs({"input_sha256": bad}, tmp_path, [path])
    with pytest.raises(RuntimeError):
        g6._verify_g5_inputs(m, tmp_path, [path, path])
    path.unlink()
    with pytest.raises(RuntimeError):
        g6._verify_g5_inputs(m, tmp_path, [path])


def test_input_outside_root(tmp_path):
    with pytest.raises(RuntimeError, match="outside"):
        g6._verify_g5_inputs({"input_sha256": {}}, tmp_path, [tmp_path.parent / "outside"])
