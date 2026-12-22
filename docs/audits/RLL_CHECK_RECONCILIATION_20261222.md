# RLL Check Reconciliation — mapping and minimal duplicate-call reduction

- Audit date: 2026-12-22
- Baseline commit: `99ecccfe2e10c12e4caab635fddbe0df1639ae35`
- Candidate branch: `audit/rll-check-reconcile-20261222-v1`
- Scope: one active workflow, `.github/workflows/academic-parameter-governance.yml`, plus the active convention-check workflow.
- Status: `PATCH_CANDIDATE`; CI receipt for candidate: `TOKEN_VAZIO_RECEIPT_NOT_RUN_YET`; `claim_allowed=false`.
- This is an invocation reconciliation, not a deletion of checker implementations, test cases, historical workflows, receipts, or data.

## Canonical invariant → checker → workflow → receipt mapping

| invariant / obligation | canonical checker | workflow step / context | receipt | treatment |
|---|---|---|---|---|
| Parameter registry is schema-valid; literature and authorial parameters remain separated; fitted/free/nuisance metadata and claim policy are declared | `tools/validate_academic_parameter_registry.py` | Academic Parameter Governance: integrated wrapper step | Workflow artifact `academic-parameter-governance-policy-<run_id>-<job>`; candidate receipt pending | Invoke once: wrapper calls validator internally. Removed the explicit standalone invocation only. |
| Current results table includes expected model classes, valid N/k/dof, IC ranking, boundary/collapse flags and claim status | `tools/scan_rll_model_evidence.py` | Same integrated wrapper step | Same run artifact and console output; candidate receipt pending | Invoke once: wrapper calls scanner with default input and registry, and `--no-write`. Removed the explicit standalone scanner invocation only. |
| Integrated registry + evidence scan output flow is non-writing and fail-closed | `tools/run_rll_academic_claim_governance.py --no-write` | Academic Parameter Governance: `Run integrated registry validation and evidence scan (single invocation)` | CI check run and policy artifact; `TOKEN_VAZIO` until candidate PR checks finish | Retained as canonical entry point. |
| H0/r_d ablation matrix is constructible and policy-valid | `tools/make_h0_rd_ablation_matrix.py --no-write` | Dedicated step | Same policy artifact; receipt pending | Preserved; distinct invariant. |
| Outcome protocol handles each declared status (CLAIM_BLOCKED, PASS_LIMITED, PARTIAL, TOKEN_VAZIO, AUDIT_FAIL, RUNTIME_PENDING) | `tools/apply_rll_outcome_protocol.py --no-write --status <status>` | One workflow step with six distinct status inputs | Same policy artifact; receipt pending | Preserved; status parameterization is coverage, not duplicate invocation. |
| Real-data boundary, checksums and claim boundary are finalized | `tools/ci/real_data_workflow_policy.sh` sourced and its helper functions | Finalize canonical real-data policy checksums | Uploaded policy artifact, always() | Preserved; output is custody/provenance receipt. |
| Required structure_d output files exist | `scripts/check_structure_d_required_outputs.sh` | Convention Consistency Check: dedicated step | CI check context `check-conventions`; current candidate invocation is not triggered by this PR path | Preserve; this is file-existence invariant. |
| Classic model/dataset coverage is valid while real profiles are explicitly excluded from that classic map | `scripts/check_structure_d_model_dataset_coverage.sh` | Convention Consistency Check: dedicated step | CI context `check-conventions` | Preserve; coverage semantics differ from output presence. |
| Canonical formula convention is not contradicted in Markdown/TeX | `scripts/check_convention_conflicts.sh` | Convention Consistency Check: dedicated step | CI context `check-conventions` | Preserve; semantic/textual contradiction check is distinct. |

## Proven duplicate calls removed in the candidate

The baseline workflow had explicit direct calls to:
1. `python3 tools/validate_academic_parameter_registry.py`
2. `python3 tools/scan_rll_model_evidence.py --no-write`

Immediately after, it called `tools/run_rll_academic_claim_governance.py --no-write`. Source inspection proves this wrapper invokes the validator directly, then runs the scanner with the same default input CSV, parameter registry, JSON/Markdown output paths, and the same `--no-write` mode. Thus the two preceding calls duplicate exactly those invariants within the same workflow/job/commit. The candidate removes only these two standalone steps and renames the integrated step to make the coverage explicit.

No checker implementation is deleted; no required outcome status, ablation, policy checksum, artifact upload, or claim-boundary reminder is removed. The workflow stays read-only and the artifact step remains `if: always()`.

## Overlap classified as non-duplicate

- Structure-d required outputs vs dataset/model coverage: different invariants.
- Formula convention scan vs registry/schema governance: different subject and failure modes.
- Six outcome statuses: different input cases intentionally exercise one checker.
- Artifact upload and checksum finalization: custody stages; not repeated validation.
- `NOVOexport/legacy-workflows/20261107/`: historical copies. Do not delete or treat as active CI without an explicit archive policy.
- `docs/yml/WORKFLOW_EXECUTION_MAP.md`: generated audit snapshot dated 2026-07-03 and tied to commit `9298073...`; useful lineage, but stale as authoritative current workflow inventory. Its `TOKEN_VAZIO` fields remain gaps, not values to infer.

## Typed gaps / useful-empty tokens

- `TOKEN_VAZIO_RECEIPT_NOT_RUN_YET`: candidate branch PR CI has not produced receipts at the time of authoring.
- `TOKEN_VAZIO_BRANCH_PROTECTION`: external required-check configuration not verified by this file audit.
- `TOKEN_VAZIO_CHECK_LANGUAGE_CONSUMER`: the claim-language checker is present in workflow path filters but not invoked as a step in this specific workflow; no assertion made about its wiring elsewhere.
- `TOKEN_VAZIO_COMPLETE_WORKFLOW_CENSUS`: this patch is scoped to named workflows; not a repo-wide assertion that every duplicate in the repository has been mapped.

A token is retained only where the relevant observation is absent. It is not replaced with zero, PASS, or inferred value.

## Non-regression acceptance gates

1. Candidate CI must complete; parse/YAML validation and the academic-governance workflow must pass.
2. Confirm wrapper exits with the same exit code and output claim status as baseline for frozen inputs.
3. Confirm baseline and candidate each execute validator once and scanner once in the integrated workflow.
4. Confirm the six outcome statuses, ablation matrix generation, policy checksum/claim-boundary artifact, and upload remain present.
5. No changes to `main`, `rll/lab`, datasets, covariance, likelihood, priors, parameter estimates, Supabase append-only tables, or historic receipts.
6. If candidate CI reveals changed failure semantics or a missing output, revert this isolated commit; do not relax a check or adjust thresholds.
7. Do not merge until human review and required CI are green. No auto-merge.

## Evidence links

- [Baseline workflow](https://github.com/instituto-Rafael/relativity-living-light/blob/99ecccfe2e10c12e4caab635fddbe0df1639ae35/.github/workflows/academic-parameter-governance.yml)
- [Registry checker](https://github.com/instituto-Rafael/relativity-living-light/blob/99ecccfe2e10c12e4caab635fddbe0df1639ae35/tools/validate_academic_parameter_registry.py)
- [Evidence scanner](https://github.com/instituto-Rafael/relativity-living-light/blob/99ecccfe2e10c12e4caab635fddbe0df1639ae35/tools/scan_rll_model_evidence.py)
- [Integrated wrapper](https://github.com/instituto-Rafael/relativity-living-light/blob/99ecccfe2e10c12e4caab635fddbe0df1639ae35/tools/run_rll_academic_claim_governance.py)
- [Convention workflow](https://github.com/instituto-Rafael/relativity-living-light/blob/99ecccfe2e10c12e4caab635fddbe0df1639ae35/.github/workflows/convention-check.yml)
- [Workflow execution map snapshot (stale by its own date/commit)](https://github.com/instituto-Rafael/relativity-living-light/blob/99ecccfe2e10c12e4caab635fddbe0df1639ae35/docs/yml/WORKFLOW_EXECUTION_MAP.md)
