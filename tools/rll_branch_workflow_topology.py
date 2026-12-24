#!/usr/bin/env python3
"""Read-only Git branch/workflow topology receipt; never dispatch or promote science.

The canonical current-worktree inventory remains tools/workflow_contract_sync.py.
This module only *observes* the four named remote branch snapshots and their
path/commit deltas. Branch drift is evidence, not approval for blind merging.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

SCHEMA = "rll.branch_workflow_topology.v1"
BRANCHES = ("main", "rll/lab", "rll/integration", "rll/release")
ACTIVE = re.compile(r"^  active_workflows: (?P<n>[0-9]+)\s*$", re.MULTILINE)
CONTRACT = ".github/workflow-contract.yml"
WORKFLOWS = ".github/workflows"


def git(root: Path, *args: str) -> tuple[bool, str]:
    """Explicit argv only; no shell, fetch, commit, mutate, network or credentials."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), *args], text=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15,
            check=False, encoding="utf-8", errors="replace",
        )
    except (OSError, subprocess.TimeoutExpired):
        return False, ""
    return result.returncode == 0, result.stdout.strip()


def branch_ref(branch: str) -> str:
    if branch not in BRANCHES:
        raise ValueError("UNAUTHORIZED_REF")
    return "refs/remotes/origin/" + branch


def active_expected(text: str) -> int | None:
    found = ACTIVE.findall(text)
    return int(found[0]) if len(found) == 1 else None


def workflow_paths(paths: str) -> list[str]:
    prefix = WORKFLOWS + "/"
    return sorted({name for name in paths.splitlines()
                   if name.startswith(prefix)
                   and name.count("/") == 2
                   and name.endswith((".yml", ".yaml"))})


def snapshot(root: Path, branch: str) -> dict:
    ref = branch_ref(branch)
    exists, commit = git(root, "rev-parse", "--verify", ref + "^{commit}")
    if not exists or not re.fullmatch(r"[0-9a-f]{40}", commit):
        return {"branch": branch, "ref": ref, "state": "TOKEN_VAZIO_REF_UNAVAILABLE",
                "commit": None, "actual": None, "expected": None, "paths": None,
                "contract_state": "NOT_EVALUATED"}
    ok, listing = git(root, "ls-tree", "-r", "--name-only", ref, "--", WORKFLOWS)
    if not ok:
        return {"branch": branch, "ref": ref, "state": "TOKEN_VAZIO_TREE_UNAVAILABLE",
                "commit": commit, "actual": None, "expected": None, "paths": None,
                "contract_state": "NOT_EVALUATED"}
    names = workflow_paths(listing)
    got, content = git(root, "show", f"{ref}:{CONTRACT}")
    expected = active_expected(content) if got else None
    contract_state = ("TOKEN_VAZIO_CONTRACT_INVALID_OR_MISSING" if expected is None else
                      "MATCH" if expected == len(names) else "DRIFT")
    return {"branch": branch, "ref": ref, "state": "OBSERVED_REMOTE_REF",
            "commit": commit, "actual": len(names), "expected": expected,
            "paths": names, "contract_state": contract_state,
            "path_set_sha256": hashlib.sha256("\n".join(names).encode()).hexdigest()}


def compare(root: Path, older: dict, newer: dict) -> dict:
    pair = {"base": older["branch"], "head": newer["branch"],
            "state": "TOKEN_VAZIO_COMPARABILITY", "base_only_commits": None,
            "head_only_commits": None, "base_only_workflows": None,
            "head_only_workflows": None}
    if older["state"] != "OBSERVED_REMOTE_REF" or newer["state"] != "OBSERVED_REMOTE_REF":
        return pair
    left, right = set(older["paths"]), set(newer["paths"])
    pair["base_only_workflows"] = sorted(left - right)
    pair["head_only_workflows"] = sorted(right - left)
    ok, counts = git(root, "rev-list", "--left-right", "--count",
                     older["commit"] + "..." + newer["commit"])
    m = re.fullmatch(r"([0-9]+)\s+([0-9]+)", counts) if ok else None
    if m:
        pair["base_only_commits"], pair["head_only_commits"] = map(int, m.groups())
        a, b = pair["base_only_commits"], pair["head_only_commits"]
        pair["state"] = "DIVERGED" if a and b else "IDENTICAL" if not(a or b) else "DESCENDANT" if b else "HEAD_BEHIND"
    else:
        pair["state"] = "TOKEN_VAZIO_COMMIT_GRAPH_UNAVAILABLE"
    return pair


def build(root: Path) -> dict:
    root = root.resolve()
    snap = {b: snapshot(root, b) for b in BRANCHES}
    # The order is the declared maturity route, not an implied equivalence.
    edges = [compare(root, snap[a], snap[b]) for a, b in
             (("rll/lab", "rll/integration"),
              ("rll/integration", "rll/release"),
              ("rll/release", "main"),
              ("rll/lab", "main"))]
    valid = all(x["state"] == "OBSERVED_REMOTE_REF" for x in snap.values())
    # Edge order is source -> destination. HEAD_BEHIND means the source owns
    # commits not yet in the destination: a pending fast-forward promotion.
    # DESCENDANT means the destination advanced without the declared source.
    risky = any(e["state"] not in ("IDENTICAL", "HEAD_BEHIND") for e in edges)
    contract_drift = any(s["contract_state"] != "MATCH" for s in snap.values())
    head_ok, head = git(root, "rev-parse", "--verify", "HEAD^{commit}")
    return {"schema": SCHEMA, "scope": "READ_ONLY_BRANCH_WORKFLOW_TOPOLOGY",
            "head": head if head_ok else "TOKEN_VAZIO_LOCAL_HEAD",
            "source_state": "ALL_REFS_OBSERVED" if valid else "PARTIAL_REFERENCES",
            "branches": [snap[b] for b in BRANCHES], "edges": edges,
            "promotion_blocked": risky or not valid or contract_drift,
            "claim_allowed": False, "publication_effect": "NONE",
            "unknown_policy": "MISSING_REF_AND_MISSING_CONTRACT_ARE_NOT_ZERO",
            "next": "REVIEW_DIFF_AND_GATE_EACH_BRANCH_NO_AUTOMERGE"}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path.cwd())
    parser.add_argument("--output-dir", type=Path,
                        default=Path("artifacts/workflow-branch-reconciliation"))
    args = parser.parse_args()
    report = build(args.repo_root)
    output = args.output_dir if args.output_dir.is_absolute() else args.repo_root / args.output_dir
    output.mkdir(parents=True, exist_ok=True)
    (output / "receipt.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"state": report["source_state"],
                      "promotion_blocked": report["promotion_blocked"],
                      "branch_workflows": {b["branch"]: b["actual"] for b in report["branches"]},
                      "claim_allowed": False}, sort_keys=True))
    # A successful audit is not approval for promotion. Missing data remain gaps.
    return 0


if __name__ == "__main__":
    sys.exit(main())
