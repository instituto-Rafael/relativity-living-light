"""Synthetic read-only git fixtures; exercise branch DAG and typed gaps."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from tools.rll_branch_workflow_topology import (active_expected, branch_ref, build,
                                               compare, workflow_paths)


def call(repo: Path, *argv: str) -> str:
    p = subprocess.run(["git", "-C", str(repo), *argv], check=True,
                       stdout=subprocess.PIPE, text=True)
    return p.stdout.strip()


def fixture(tmp_path: Path) -> Path:
    root = tmp_path / "repo"
    (root / ".github" / "workflows").mkdir(parents=True)
    call(root, "init", "-q")
    call(root, "config", "user.name", "Synthetic RLL Gate")
    call(root, "config", "user.email", "synthetic@example.invalid")
    (root / ".github" / "workflows" / "a.yml").write_text("name: A\n", encoding="utf-8")
    (root / ".github" / "workflow-contract.yml").write_text(
        "inventory:\n  active_workflows: 1\n", encoding="utf-8")
    call(root, "add", ".")
    call(root, "commit", "-qm", "fixture base")
    first = call(root, "rev-parse", "HEAD")
    for branch in ("main", "rll/lab", "rll/integration", "rll/release"):
        call(root, "update-ref", branch_ref(branch), first)
    return root


def test_names_are_not_shell_inputs():
    assert branch_ref("main") == "refs/remotes/origin/main"
    import pytest
    with pytest.raises(ValueError):
        branch_ref("main;rm -rf /tmp")


def test_typed_missing_not_zero(tmp_path):
    root = fixture(tmp_path)
    call(root, "update-ref", "-d", branch_ref("rll/release"))
    result = build(root)
    row = next(x for x in result["branches"] if x["branch"] == "rll/release")
    assert row["actual"] is None and row["expected"] is None
    assert row["state"] == "TOKEN_VAZIO_REF_UNAVAILABLE"
    assert result["promotion_blocked"] and result["claim_allowed"] is False


def test_matching_roots_keep_claims_blocked(tmp_path):
    result = build(fixture(tmp_path))
    assert result["source_state"] == "ALL_REFS_OBSERVED"
    assert all(x["actual"] == x["expected"] == 1 for x in result["branches"])
    assert all(edge["state"] == "IDENTICAL" for edge in result["edges"])
    assert result["promotion_blocked"] is False and result["claim_allowed"] is False



def test_source_ahead_is_pending_fast_forward_not_blocked(tmp_path):
    root = fixture(tmp_path)
    base = call(root, "rev-parse", "HEAD")
    (root / "source-progress.txt").write_text("lab-only pending promotion\\n")
    call(root, "add", "source-progress.txt")
    call(root, "commit", "-qm", "lab progress")
    lab = call(root, "rev-parse", "HEAD")
    call(root, "update-ref", branch_ref("rll/lab"), lab)
    for destination in ("rll/integration", "rll/release", "main"):
        call(root, "update-ref", branch_ref(destination), base)
    report = build(root)
    lab_to_integration = next(
        edge for edge in report["edges"]
        if edge["base"] == "rll/lab" and edge["head"] == "rll/integration"
    )
    lab_to_main = next(
        edge for edge in report["edges"]
        if edge["base"] == "rll/lab" and edge["head"] == "main"
    )
    assert lab_to_integration["state"] == "HEAD_BEHIND"
    assert lab_to_integration["base_only_commits"] == 1
    assert lab_to_integration["head_only_commits"] == 0
    assert lab_to_main["state"] == "HEAD_BEHIND"
    assert report["promotion_blocked"] is False
    assert report["claim_allowed"] is False


def test_destination_ahead_is_not_silently_accepted(tmp_path):
    root = fixture(tmp_path)
    base = call(root, "rev-parse", "HEAD")
    (root / "integration-progress.txt").write_text("destination-only drift\\n")
    call(root, "add", "integration-progress.txt")
    call(root, "commit", "-qm", "integration ahead")
    destination = call(root, "rev-parse", "HEAD")
    call(root, "update-ref", branch_ref("rll/integration"), destination)
    for branch in ("rll/lab", "rll/release", "main"):
        call(root, "update-ref", branch_ref(branch), base)
    report = build(root)
    edge = next(
        item for item in report["edges"]
        if item["base"] == "rll/lab" and item["head"] == "rll/integration"
    )
    assert edge["state"] == "DESCENDANT"
    assert report["promotion_blocked"] is True
    assert report["claim_allowed"] is False

def test_detects_independent_commit_divergence(tmp_path):
    root = fixture(tmp_path)
    base = call(root, "rev-parse", "HEAD")
    (root / "feature.txt").write_text("only in lab\n")
    call(root, "add", "feature.txt")
    call(root, "commit", "-qm", "lab edit")
    lab = call(root, "rev-parse", "HEAD")
    call(root, "update-ref", branch_ref("rll/lab"), lab)
    call(root, "checkout", "-q", "--detach", base)
    (root / "other.txt").write_text("only in main\n")
    call(root, "add", "other.txt")
    call(root, "commit", "-qm", "main edit")
    main = call(root, "rev-parse", "HEAD")
    call(root, "update-ref", branch_ref("main"), main)
    report = build(root)
    edge = next(x for x in report["edges"] if x["base"] == "rll/lab" and x["head"] == "main")
    assert edge["state"] == "DIVERGED"
    assert edge["base_only_commits"] == 1 and edge["head_only_commits"] == 1
    assert report["promotion_blocked"] and report["claim_allowed"] is False


def test_inventory_mismatch_is_preserved_as_evidence(tmp_path):
    root = fixture(tmp_path)
    (root / ".github" / "workflows" / "b.yaml").write_text("name: B\n")
    call(root, "add", ".")
    call(root, "commit", "-qm", "new workflow without contract update")
    call(root, "update-ref", branch_ref("main"), call(root, "rev-parse", "HEAD"))
    report = build(root)
    main = next(x for x in report["branches"] if x["branch"] == "main")
    assert (main["actual"], main["expected"]) == (2, 1)
    assert main["contract_state"] == "DRIFT"
    assert report["promotion_blocked"] is True


def test_branch_contract_invalid_is_not_zero(tmp_path):
    root = fixture(tmp_path)
    (root / ".github" / "workflow-contract.yml").write_text("inventory: {}\n")
    call(root, "add", ".")
    call(root, "commit", "-qm", "bad contract")
    call(root, "update-ref", branch_ref("rll/integration"), call(root, "rev-parse", "HEAD"))
    result = build(root)
    integration = next(x for x in result["branches"] if x["branch"] == "rll/integration")
    assert integration["contract_state"] == "TOKEN_VAZIO_CONTRACT_INVALID_OR_MISSING"
    assert integration["expected"] is None


def test_path_filter_excludes_nested_and_non_yaml():
    paths = ".github/workflows/foo.yml\n.github/workflows/sub/bar.yaml\n.github/workflows/A.yaml\n.github/workflows/foo.txt"
    assert workflow_paths(paths) == [".github/workflows/A.yaml", ".github/workflows/foo.yml"]
    assert active_expected("inventory:\n  active_workflows: 0\n") == 0
    assert active_expected("active_workflows: 0\n") is None


def test_read_only_does_not_change_head(tmp_path):
    root = fixture(tmp_path)
    before = call(root, "status", "--porcelain=v1")
    head = call(root, "rev-parse", "HEAD")
    build(root)
    assert call(root, "status", "--porcelain=v1") == before
    assert call(root, "rev-parse", "HEAD") == head
