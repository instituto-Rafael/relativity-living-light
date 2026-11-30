#!/usr/bin/env python3
"""Read-only, fail-closed RLL orchestration topology and contract reconciliation.

Reuses the existing catalog and inventory producers. Structural PASS is scoped;
branch ancestry, a successful run, and a physical/scientific claim are separate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from tools import workflow_contract_sync
from tools import workflow_orchestrator
from tools.branch_maturity_gate import promotion_for

SCHEMA = "rll.pipeline_reconciliation.v1"
BRANCHES = ("rll/lab", "rll/integration", "rll/release", "main")
TOPOLOGY_EDGES = (
    ("work/reconciliation-preflight", "rll/lab"),
    ("rll/lab", "rll/integration"),
    ("rll/integration", "rll/release"),
    ("rll/release", "main"),
)
INVALID_EDGES = (
    ("main", "rll/lab"),
    ("work/reconciliation-preflight", "main"),
    ("rll/release", "rll/integration"),
)
ANCHORS = (
    ".github/workflow-contract.yml",
    ".github/workflow-orchestrator/session.yml",
    ".github/workflows/unified-workflow-session-orchestrator.yml",
    ".github/workflows/rll-pipeline-linear-completo.yml",
    ".github/workflows/real-data-complete-execution.yml",
    ".github/workflows/rll-canonical-family-pipeline-v1.yml",
    ".github/workflows/workflow-contract-sync.yml",
    ".github/workflows/branch-maturity-v2.yml",
    "tools/workflow_orchestrator.py",
    "tools/workflow_contract_sync.py",
    "tools/branch_maturity_gate.py",
)
EVENTS_REQUIRED = {
    ".github/workflows/unified-workflow-session-orchestrator.yml": {"pull_request", "workflow_dispatch"},
    ".github/workflows/rll-pipeline-linear-completo.yml": {"pull_request", "workflow_call", "workflow_dispatch"},
    ".github/workflows/real-data-complete-execution.yml": {"pull_request", "workflow_dispatch"},
    ".github/workflows/rll-canonical-family-pipeline-v1.yml": {"pull_request"},
    ".github/workflows/workflow-contract-sync.yml": {"pull_request", "workflow_dispatch"},
    ".github/workflows/branch-maturity-v2.yml": {"pull_request"},
}


def missing_type(value: Any, supplied: bool = True) -> str:
    if not supplied:
        return "TOKEN_VAZIO_ABSENT"
    if value is None:
        return "TOKEN_VAZIO_NULL"
    if value is False:
        return "EXPLICIT_FALSE"
    if value == "":
        return "TOKEN_VAZIO_EMPTY_STRING"
    if isinstance(value, str) and not value.strip():
        return "TOKEN_VAZIO_WHITESPACE"
    if isinstance(value, (int, float)) and not isinstance(value, bool) and value == 0:
        return "EXPLICIT_ZERO"
    return "PRESENT"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_output(root: Path, *args: str) -> str | None:
    try:
        p = subprocess.run(["git", *args], cwd=root, check=False,
                           capture_output=True, text=True, timeout=8)
        return p.stdout.strip() if p.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def ancestry_probe(root: Path) -> dict[str, Any]:
    """No fetch, no mutation. Missing refs are typed unknown, not zero."""
    refs = {name: git_output(root, "rev-parse", "--verify", "refs/remotes/origin/" + name)
            for name in BRANCHES}
    pairs = (("main", "rll/lab"), ("rll/lab", "rll/integration"),
             ("rll/integration", "rll/release"), ("rll/release", "main"))
    results = []
    for left, right in pairs:
        observed = None
        if refs[left] and refs[right]:
            observed = git_output(root, "rev-list", "--left-right", "--count",
                                  f"{refs[left]}...{refs[right]}")
        if observed and re.fullmatch(r"\d+\s+\d+", observed):
            left_only, right_only = map(int, observed.split())
            status = "DIVERGED" if left_only and right_only else (
                "IDENTICAL" if not left_only and not right_only else
                ("RIGHT_AHEAD" if right_only else "LEFT_AHEAD"))
            results.append({"left": left, "right": right, "left_only": left_only,
                            "right_only": right_only, "state": status})
        else:
            results.append({"left": left, "right": right, "left_only": None,
                            "right_only": None,
                            "state": "TOKEN_VAZIO_BRANCH_ANCESTRY_NOT_FETCHED"})
    return {"refs": {k: (v or "TOKEN_VAZIO_REF_NOT_FETCHED") for k, v in refs.items()},
            "pairs": results, "remote_fetch_performed": False}


def branch_inventory_probe(root: Path) -> dict[str, Any]:
    """Observe each remote branch's executable workflow/contract snapshot.

    No network, writes, ref creation or implicit promotion; missing refs are None.
    """
    branches: list[dict[str, Any]] = []
    for branch in BRANCHES:
        ref = "refs/remotes/origin/" + branch
        commit = git_output(root, "rev-parse", "--verify", ref + "^{commit}")
        if not commit or not re.fullmatch(r"[0-9a-f]{40}", commit):
            branches.append({"name": branch, "commit": None,
                             "workflow_count": None, "contract_count": None,
                             "state": "TOKEN_VAZIO_REF_NOT_FETCHED"})
            continue
        paths_raw = git_output(root, "ls-tree", "-r", "--name-only", commit,
                               "--", ".github/workflows")
        if paths_raw is None:
            branches.append({"name": branch, "commit": commit,
                             "workflow_count": None, "contract_count": None,
                             "state": "TOKEN_VAZIO_TREE_NOT_READ"})
            continue
        paths = sorted({p for p in paths_raw.splitlines()
                        if re.fullmatch(r"\.github/workflows/[^/]+\.(?:yml|yaml)", p)})
        source = git_output(root, "show", commit + ":.github/workflow-contract.yml")
        try:
            expected = workflow_contract_sync.read_expected(source) if source is not None else None
        except ValueError:
            expected = None
        state = ("TOKEN_VAZIO_CONTRACT_MISSING_OR_INVALID" if expected is None
                 else "MATCH" if expected == len(paths) else "DRIFT")
        branches.append({"name": branch, "commit": commit,
                         "workflow_count": len(paths), "contract_count": expected,
                         "state": state,
                         "workflow_path_sha256": hashlib.sha256(
                             "\n".join(paths).encode("utf-8")).hexdigest()})
    return {"branches": branches, "all_contracts_match":
            all(row["state"] == "MATCH" for row in branches),
            "scope": "REMOTE_REF_SNAPSHOTS_ONLY", "claim_allowed": False}



def _needs_as_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value]
    if isinstance(value, list) and all(isinstance(x, str) for x in value):
        return value
    raise ValueError("needs must be a string or list of strings")


def verify_job_graph(doc: dict[str, Any], rel: str, repo: Path) -> tuple[list[dict], list[str]]:
    """Validate local reusable workflows and job DAG, without dispatching anything."""
    jobs = doc.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        raise ValueError(f"{rel}: jobs missing or empty")
    edges: list[dict] = []
    issues: list[str] = []
    deps: dict[str, list[str]] = {}
    for job_name, job in jobs.items():
        if not isinstance(job, dict):
            raise ValueError(f"{rel}: invalid job {job_name}")
        deps[job_name] = _needs_as_list(job.get("needs"))
        for needed in deps[job_name]:
            if "$"+"{{" in needed:
                issues.append(f"TOKEN_VAZIO_DYNAMIC_NEEDS:{rel}:{job_name}")
            elif needed not in jobs:
                raise ValueError(f"{rel}:{job_name} needs missing job {needed}")
            elif needed == job_name:
                raise ValueError(f"{rel}:{job_name} depends on itself")
            else:
                edges.append({"from": f"{rel}#{needed}", "to": f"{rel}#{job_name}",
                              "kind": "NEEDS"})
        value = job.get("uses", "")
        if isinstance(value, str) and value.startswith("./.github/workflows/"):
            target = value[2:]
            if not (repo / target).is_file():
                raise ValueError(f"{rel}:{job_name} references missing workflow {target}")
            target_doc = workflow_orchestrator.load_workflow(repo / target)
            if "workflow_call" not in workflow_orchestrator.workflow_triggers(target_doc):
                raise ValueError(f"{rel}:{job_name} target lacks workflow_call: {target}")
            edges.append({"from": rel, "to": target, "kind": "REUSABLE_WORKFLOW"})
    state: dict[str, int] = {}
    def dfs(node: str) -> None:
        if state.get(node) == 1:
            raise ValueError(f"{rel}: dependency cycle involving {node}")
        if state.get(node) == 2:
            return
        state[node] = 1
        for parent in deps[node]:
            if parent in jobs and parent != node:
                dfs(parent)
        state[node] = 2
    for job_name in jobs:
        dfs(job_name)
    return edges, issues


def evaluate(root: Path) -> tuple[dict[str, Any], bool]:
    root = root.resolve()
    residuals: list[str] = []
    risks: list[str] = []
    hashes: list[dict[str, str]] = []
    for rel in ANCHORS:
        path = root / rel
        if not path.is_file() or path.is_symlink():
            residuals.append("TOKEN_VAZIO_CRITICAL_SOURCE:" + rel)
            continue
        hashes.append({"path": rel, "sha256": sha256_file(path)})
    contract = None
    catalog = None
    profiles: dict[str, Any] = {}
    nodes: list[dict[str, Any]] = []
    edges: list[dict[str, Any]] = []
    if (root / ".github/workflow-contract.yml").is_file():
        try:
            contract = workflow_contract_sync.evaluate(
                root, Path(".github/workflow-contract.yml"), write=False)
            if contract.decision != "PASS":
                residuals.extend(contract.residuals or ["WORKFLOW_CONTRACT_NOT_PASS"])
        except (OSError, ValueError) as exc:
            residuals.append("WORKFLOW_CONTRACT_PARSE_ERROR:" + str(exc))
    if (root / ".github/workflow-orchestrator/session.yml").is_file():
        try:
            catalog = workflow_orchestrator.load_and_expand_catalog(
                root / ".github/workflow-orchestrator/session.yml")
            for name in sorted(catalog["profiles"]):
                selected = workflow_orchestrator.select_workflows(catalog, name)
                profiles[name] = {"workflow_ids": [s.workflow_id for s in selected],
                                  "total_timeout_minutes": sum(s.timeout_minutes for s in selected),
                                  "max_in_flight": 1, "execution": "NOT_RUN"}
            for item in catalog["workflows"]:
                edges.append({"from": str(item.get("source_manifest", "session.yml")),
                              "to": str(item["file"]), "kind": "CATALOG_ROUTE",
                              "enabled": item.get("enabled", True)})
            risks.extend(catalog.get("catalog_residuals", []))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            residuals.append("CATALOG_INVALID:" + str(exc))
    for rel, expected in EVENTS_REQUIRED.items():
        path = root / rel
        if not path.is_file():
            continue
        try:
            doc = workflow_orchestrator.load_workflow(path)
            events = workflow_orchestrator.workflow_triggers(doc)
            absent = sorted(expected - events)
            if absent:
                raise ValueError(f"missing expected events {absent}")
            job_edges, warnings = verify_job_graph(doc, rel, root)
            edges.extend(job_edges)
            risks.extend(warnings)
            nodes.append({"path": rel, "triggers": sorted(events),
                          "job_count": len(doc["jobs"]), "sha256": sha256_file(path)})
        except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError) as exc:
            residuals.append("WORKFLOW_GATE_INVALID:" + rel + ":" + str(exc))
    try:
        if not all(promotion_for(h, b).valid for h, b in TOPOLOGY_EDGES):
            residuals.append("TOPOLOGY_ALLOWLIST_BROKEN")
        if any(promotion_for(h, b).valid for h, b in INVALID_EDGES):
            residuals.append("TOPOLOGY_DENYLIST_BROKEN")
    except (ValueError, TypeError) as exc:
        residuals.append("TOPOLOGY_GATE_ERROR:" + str(exc))
    branch = ancestry_probe(root)
    branch_inventory = branch_inventory_probe(root)
    if not branch_inventory["all_contracts_match"]:
        risks.append("BRANCH_WORKFLOW_CONTRACT_DRIFT_OR_UNKNOWN_REVIEW_REQUIRED")
    if any(v["state"].startswith("TOKEN_VAZIO") for v in branch["pairs"]):
        risks.append("TOKEN_VAZIO_BRANCH_ANCESTRY_NOT_FETCHED")
    elif any(v["state"] == "DIVERGED" for v in branch["pairs"]):
        risks.append("BRANCH_HISTORY_DIVERGENCE_REVIEW_REQUIRED")
    material = json.dumps(hashes, sort_keys=True, separators=(",", ":")).encode("utf-8")
    receipt = {
        "schema": SCHEMA, "scope": "STRUCTURE_AND_GOVERNANCE_ONLY",
        "claim_allowed": False, "publication_effect": "NONE", "merge_allowed": False,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source_revision": git_output(root, "rev-parse", "HEAD") or "TOKEN_VAZIO_HEAD_NOT_AVAILABLE",
        "workflow_contract": None if contract is None else {
            "expected": contract.expected, "actual": contract.actual,
            "decision": contract.decision},
        "catalog_sha256": catalog.get("catalog_sha256") if catalog else None,
        "catalog_profiles": profiles,
        "workflow_nodes": nodes, "edges": edges,
        "branch_ancestry": branch, "branch_workflow_inventory": branch_inventory,
        "sources": hashes,
        "source_set_sha256": hashlib.sha256(material).hexdigest(),
        "blocking_residuals": sorted(set(residuals)),
        "scoped_risks": sorted(set(risks)),
        "decision": "BLOCKED_STRUCTURE" if residuals else "PASS_SCOPED_STRUCTURE",
        "evidence": "LOCAL_STATIC_AUDIT_ONLY",
        "claims_not_covered": ["CI_EXECUTION", "RUNTIME_DISPATCH", "BRANCH_MERGE",
                               "PHYSICAL_VALIDATION", "INDEPENDENT_ACADEMIC_REPLICATION"],
        "rollback": "revert the reviewed PR without deleting baseline files",
    }
    return receipt, not residuals


def write_receipt(payload: dict[str, Any], output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    (output / "RECEIPT.json").write_text(
        json.dumps(payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    lines = ["# RLL pipeline reconciliation — scoped receipt", "",
             f"- Decision: **{payload['decision']}**",
             f"- Git HEAD: \`{payload['source_revision']}\`",
             f"- Contract: \`{payload['workflow_contract']}\`",
             f"- Profiles: \`{len(payload['catalog_profiles'])}\`",
             f"- Workflow nodes audited: \`{len(payload['workflow_nodes'])}\`",
             f"- Typed blocking residuals: \`{payload['blocking_residuals']}\`",
             f"- Typed nonblocking risks: \`{payload['scoped_risks']}\`",
             "- No merges, dispatches, scientific claims or external data writes.",
             "", "SOURCE != ARTIFACT != EXECUTION != EVIDENCE != CLAIM", ""]
    (output / "R3.md").write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--output-dir", type=Path,
                        default=Path("artifacts/rll-pipeline-reconciliation"))
    args = parser.parse_args(argv)
    try:
        payload, ok = evaluate(args.root)
    except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError) as exc:
        payload, ok = {"schema": SCHEMA, "decision": "BLOCKED_UNHANDLED_SOURCE",
                       "claim_allowed": False, "publication_effect": "NONE",
                       "error": type(exc).__name__ + ":" + str(exc),
                       "blocking_residuals": ["TOKEN_VAZIO_UNHANDLED_SOURCE"],
                       "scoped_risks": [], "source_revision": "TOKEN_VAZIO",
                       "workflow_contract": None, "catalog_profiles": {}, "workflow_nodes": []}, False
    write_receipt(payload, args.output_dir)
    print(json.dumps({"decision": payload["decision"],
                      "blocking_residuals": payload["blocking_residuals"],
                      "scoped_risks": payload["scoped_risks"]}, ensure_ascii=False))
    return 0 if ok else 2


if __name__ == "__main__":
    raise SystemExit(main())
