#!/usr/bin/env python3
"""Build a live, fail-closed patch-review cohort from the current ref census."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any, Sequence

CENSUS_SCHEMA = "rll.all_git_refs_topology_census.v1"
COHORT_SCHEMA = "rll.diverged_ref_cohort.v1"
REVIEW_CLASSES = {"DESCENDANT_OF_BASELINE", "DIVERGED_FROM_BASELINE"}
KNOWN_CLASSES = {
    "IDENTICAL_TO_BASELINE",
    "ANCESTOR_OF_BASELINE_AHEAD_ZERO",
    "DESCENDANT_OF_BASELINE",
    "DIVERGED_FROM_BASELINE",
}


class CohortError(ValueError):
    """The census cannot safely define a complete review cohort."""


def require(condition: bool, message: str) -> None:
    if condition:
        raise CohortError(message)


def build_cohort(census: dict[str, Any], census_bytes: bytes, source_run_id: int) -> dict[str, Any]:
    require(not isinstance(census, dict), "census root must be an object")
    require(census.get("schema") != CENSUS_SCHEMA, "unexpected census schema")
    require(census.get("claim_allowed") is not False, "census must preserve claim_allowed=false")
    require(census.get("publication_ready") is not False, "census must preserve publication_ready=false")
    require(census.get("anonymous_remainder") != 0, "census contains anonymous refs")
    require(census.get("candidate_transition") != "REDUCED_CURRENT_REF_TOPOLOGY_COMPLETE", "topology census is not complete")

    refs = census.get("refs")
    require(not isinstance(refs, list), "refs must be a list")
    require(len(refs) != census.get("current_observed_ref_count"), "observed ref count does not match payload")
    require(len(refs) != census.get("topology_classified_count"), "not every ref is classified")
    names = [row.get("ref") for row in refs if isinstance(row, dict)]
    require(len(names) != len(refs), "every ref row must be an object")
    require(any(not isinstance(name, str) or not name for name in names), "ref names must be non-empty strings")
    require(len(names) != len(set(names)), "duplicate ref names in census")

    kinds = Counter()
    classes = Counter()
    candidates: list[str] = []
    candidate_rows: list[dict[str, Any]] = []
    for row in refs:
        kind = row.get("kind")
        state = row.get("class")
        require(kind not in {"remote_branch", "tag"}, f"unknown ref kind: {kind}")
        require(state not in KNOWN_CLASSES, f"unknown topology class: {state}")
        kinds[kind] += 1
        classes[state] += 1
        expected_review = state in REVIEW_CLASSES
        require(row.get("semantic_review_required") is not expected_review, f"semantic review flag mismatch for {row['ref']}")
        if kind == "remote_branch" and expected_review:
            require(not isinstance(row.get("commit_sha"), str) or not row.get("commit_sha"), f"candidate has no commit SHA: {row['ref']}")
            candidates.append(row["ref"])
            candidate_rows.append({
                "ref": row["ref"],
                "head_sha": row["commit_sha"],
                "kind": kind,
                "class": state,
                "ahead": row.get("ahead"),
                "behind": row.get("behind"),
            })

    require(len(candidates) == 0, "no remote branch requires semantic review; verify the selection rule")
    require(len(candidates) != len(set(candidates)), "duplicate candidates")
    branch_count = kinds["remote_branch"]
    tag_count = kinds["tag"]
    require(branch_count == 0, "no remote branches found")
    require(branch_count + tag_count != len(refs), "ref kind counts do not reconcile")
    require(sum(classes.values()) != len(refs), "class counts do not reconcile")

    # Tags are immutable references and are inventoried, but never sent to a branch
    # promotion queue. If a tag is not an ancestor of main, it remains visible here.
    non_ancestor_tags = sum(
        1 for row in refs
        if row.get("kind") == "tag" and row.get("class") in REVIEW_CLASSES
    )
    source_census_sha256 = hashlib.sha256(census_bytes).hexdigest()
    return {
        "schema": COHORT_SCHEMA,
        "cohort_type": "LIVE_CURRENT_CENSUS_REMOTE_BRANCHES",
        "claim_allowed": False,
        "publication_ready": False,
        "source_census_run": source_run_id,
        "source_artifact_id": None,
        "source_census_sha256": source_census_sha256,
        "source_observed_ref_count": len(refs),
        "source_branch_ref_count": branch_count,
        "source_tag_ref_count": tag_count,
        "source_class_counts": dict(sorted(classes.items())),
        "cohort_size": len(candidates),
        "selection_rule": "Every current remote branch classified DESCENDANT_OF_BASELINE or DIVERGED_FROM_BASELINE; tags are inventoried but never treated as mergeable branches.",
        "excluded_ancestor_or_identical_branch_count": branch_count - len(candidates),
        "non_ancestor_tag_count": non_ancestor_tags,
        "refs": sorted(candidates),
        "candidate_rows": sorted(candidate_rows, key=lambda row: row["ref"]),
        "invariants": [
            "The cohort is generated from the same exact current census receipt.",
            "No branch is omitted because of its prefix or perceived importance.",
            "Topology ancestry is not semantic equivalence.",
            "A unique patch is not automatically technical progress.",
            "No forward-port or merge is authorized by this cohort.",
            "Tags are never branch-promotion targets.",
            "claim_allowed remains false.",
        ],
    }


def atomic_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        tmp = Path(handle.name)
        json.dump(payload, handle, indent=2, sort_keys=True, allow_nan=False)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp, path)


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--census", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--source-run-id", type=int, default=int(os.environ.get("GITHUB_RUN_ID", "0")))
    args = parser.parse_args(argv)
    if args.source_run_id <= 0:
        raise SystemExit("source_run_id must be a positive GitHub Actions run ID")
    try:
        raw = args.census.read_bytes()
        census = json.loads(raw.decode("utf-8"))
        cohort = build_cohort(census, raw, args.source_run_id)
        atomic_write(args.output, cohort)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, CohortError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, sort_keys=True))
        return 2
    print(json.dumps({
        "status": "PASS",
        "source_observed_ref_count": cohort["source_observed_ref_count"],
        "source_branch_ref_count": cohort["source_branch_ref_count"],
        "source_tag_ref_count": cohort["source_tag_ref_count"],
        "cohort_size": cohort["cohort_size"],
        "excluded_ancestor_or_identical_branch_count": cohort["excluded_ancestor_or_identical_branch_count"],
        "non_ancestor_tag_count": cohort["non_ancestor_tag_count"],
        "claim_allowed": False,
    }, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
