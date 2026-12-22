# RLL P0–P10 closure and adaptive parameter orchestration

- Date: 2026-12-22
- Baseline: `99ecccfe2e10c12e4caab635fddbe0df1639ae35`
- Branch: `audit/rll-parameter-orchestrator-p0-p10-20261222-v1`
- State: `PATCH_CANDIDATE`; `claim_allowed=false`; no scientific result promoted.

## Purpose and scope

This plan reuses the existing Notion G01–G11 inventory as P0–P10. It does not create a second scientific model, dataset path, likelihood, or workflow engine. Existing executors remain authoritative where declared. The first implementation slice consolidates G4 parameter bounds, canonical starts, optimizer settings and numerical defaults into the existing G4 contract; the runner and calibration workflow now consume that contract instead of repeating those values.

## P0–P10 acceptance map

| Priority | Existing gate | Scope | Acceptance evidence | State at this patch |
|---|---|---|---|---|
| P0 | G01 | Orbital dynamics: perturbation composition, integrator and Newton/relativistic limits | h, h/2, h/4 convergence; conservation/invariants where applicable; independent reference cases | PARTIAL; state-vector/angular-momentum validators exist, but no integrated perturbation executor or convergence receipt; `TOKEN_VAZIO_ORBITAL_PERTURBATION_EXECUTOR` |
| P1 | G02 | Event history, causal replay, identities, epochs, units and merger lineage | deterministic replay; reject future/invalid events; no double count | BLOCKED; `event_history_v5` and `instrument_routes_v1` are absent from main; generic replay scripts do not close this gate; `TOKEN_VAZIO_EVENT_HISTORY_EXECUTOR` |
| P2 | G03 | Observation/covariance contract: order, units, masks, calibration, SPD and correlations | independent Cholesky; simultaneous permutation invariance; reject singular/indefinite inputs and overlap | PARTIAL/BLOCKED; DESI 13×13 and Pantheon STAT+SYS paths exist, but G3 compatibility/covariance receipt is still a prerequisite; depends on P1 and P7 |
| P3 | G04 | Dynamic observation operators and physical background surfaces | analytic/numeric continuity, quadrature, extreme-domain and positivity tests; preserve null limit | PARTIAL; flat-closure likelihood exists, but `dynamic_observation_operators_v1` is absent; inherited growth/CMB proxies explicitly remain unvalidated; `TOKEN_VAZIO_DYNAMIC_OBSERVATION_OPERATOR` |
| P4 | G05 | Fair model comparison under common data, priors, covariance, nuisance and normalization | multi-seed fits, boundary/profile diagnostics, holdout, χ²/AICc/BIC; evidence only when valid | LIMITED; six-model G4 and G5 builder exist; G6 sampler currently covers only LCDM/RLL and does not close the full adversarial family, perturbations or CMB |
| P5 | G06 | Derivatives, inverse/antiderivative distinction, chain rules and Jacobians over F001–F155 | analytic vs adaptive finite differences; unit/domain/singularity and round-trip tests | PARTIAL; sensitivity derivative outputs and SN identifiability diagnostics exist, but a shared verified Jacobian/derivative suite across F001–F155 is not closed |
| P6 | G07 | Whitened Jacobian, Fisher, SVD/rank/conditioning and parameter identifiability | reparameterization invariance; expose rank deficiency; do not invert singular Fisher | PARTIAL; DHA Fisher and SN boundary/identifiability tools exist, but there is no demonstrated full RLL whitened-Jacobian/Fisher/SVD closure across the parameter family |
| P7 | G08 | Primary-source data ingestion and instrument-specific calibration/provenance | version, license, units, epoch, errors and covariance bound to immutable manifests | PARTIAL; master inventory explicitly lists unresolved DESI DR1, SDSS/eBOSS, Planck, ACT/PR4, CLASS/CAMB-native RLL, MCMC and per-source custody items |
| P8 | G09 | Full regression, negative/boundary tests, exact-head CI and receipts | no skipped gate counted as PASS; exact commit/artifact digests; predecessor comparison | OPEN/BLOCKED; PR CI has queued/pending checks and two failed push-event workflows; no final green exact-head receipt yet |
| P9 | G10 | alphaXiv literature mapping, equation provenance, license and novelty boundary | primary source read and mapped to equation/claim; no novelty statement without precedence audit | PARTIAL; 7-paper literature-action matrix, bibliography validator and fail-closed tests exist; private alphaXiv authentication and full primary-source review are not confirmed |
| P10 | G11 | Reconcile original external/other-AI analyses and conflicts | source IDs/time, proposition matrix, deduplication, falsifiers and missing-source tokens | OPEN; Supabase TV09 and source-corpus recovery remain unresolved; `TOKEN_VAZIO_EXTERNAL_ANALYSIS_CORPUS` |

A gate closes only on `SOURCE → ARTIFACT → EXECUTION → EVIDENCE → DECISION`, with command, environment, inputs, real hashes, outputs, negative result, uncertainty, reviewer and rollback. `SKIP` is not `PASS`; a useful missing value remains `TOKEN_VAZIO`.

## Parameter authority and reduced manual surface

### Authority hierarchy

1. `data/contracts/rll_g4_background_tournament.v1.json`: numerical authority for G4 common bounds, model-specific bounds, canonical starts, fixed background constants, profiled nuisance count, optimizer settings and baseline numerical controls.
2. `data/inputs/cosmology_joint/parameter_origin_registry.json`: provenance authority (external, standard-extension, observational nuisance, RLL-authorial); it is metadata, not a second source of optimizer bounds.
3. `tools/run_g4_background_tournament.py`: execution engine; imports its parameter space from the G4 contract and derives `k` from the contract-declared profiled nuisance count.
4. `data/contracts/rll_g5_canonical_background_likelihood.v1.json` and G5 receipt: freeze the exact inputs, covariance, selection, nuisance and executor hashes for later inference.
5. G6 inference configuration: must be keyed to the exact G5/G4 receipt; it may not independently redefine data, bounds or priors.

### Parameter roles

- Shared fitted: `H0`, `Omega_m`, `omega_b_h2`.
- Model-specific fitted: read from each model entry in the G4 contract (LCDM, wCDM, CPL, GEDE, IDE_QrhoLambda, RLL).
- Fixed: flat geometry and `Omega_r0` as declared in G4.
- Derived: `Omega_Lambda) from closure and `r_d) from the shared declared approximation.
- Nuisance: `M_B), profiled analytically and counted in `k`.
- Excluded from this gate: growth/CMB until the model-specific perturbation/early-time contract is complete.

The operator should expose a small number of user-level choices (model family, dataset profile, prior scenario, precision/recovery profile). All dependent parameter lists, bounds, starting points, counts, numerical controls and receipts are resolved from versioned contracts.

## Adaptive policy (scientifically bounded)

Adaptive behavior is split into two different problems:

- **Numerical adaptation** may choose additional initial seeds, iteration budget, integration resolution, finite-difference tolerance or solver tolerance to diagnose convergence. The primary canonical run is preserved. Recovery runs receive separate IDs, hashes and outputs.
- **Scientific target definition** may not adapt automatically: physical bounds, priors, likelihood, selected observations, covariance, nuisance policy, model family, parameter count or data masks are frozen before inspecting fit quality. Changes to those values require a separately preregistered sensitivity branch with a reason and an explicit delta.

Current first-slice implementation reads the G4 parameter space and optimizer controls from the contract and records the adaptive guard policy. Automatic recovery remains disabled until a separate recovery runner and tests are implemented. Therefore this patch does **not** claim adaptive fitting is already running.

## Existing work reused; no parallel expansion

- G4: `tools/run_g4_background_tournament.py`.
- G5: `tools/build_g5_canonical_background_manifest.py`.
- G6: `tools/run_g6_canonical_inference.py`; current sampler coverage still has a declared model-family gap and is not upgraded here.
- Existing linear pipeline and governed workflow orchestrator remain untouched; they serve different scopes.
- No new model, dataset, covariance, likelihood term or prior is introduced.

## Tool roles and current access

- GitHub: code, tests, branches, PRs, Actions and immutable artifacts.
- Notion: decisions, roadmap, reviewed receipts and gate status.
- Supabase Rafcodephi: evidence custody and existing falsifier/gap/formula inventory; this patch used read-only inspection. No write was made because owner/receipt transaction semantics were not verified.
- alphaXiv: public alphaXiv site/MCP documentation identified; a private authenticated connector/library was not verified in this session. Do not mark individual references verified from discovery snippets alone.
- “Dermide”: no matching scientific workflow product or connected tool could be identified. Preserve as `TOKEN_VAZIO_IDENTIDADE_DERMIDE`; do not silently replace with DeepMind or another service.

## Non-regression gates

1. Existing G4 canonical values remain unchanged: common/model bounds, six-model ordering, five seeds, maxiter 250, ftol 1e-10, 4096 integration points, L-BFGS-B and null-limit starts.
2. G4 unit tests and G4/G5/G6 integration test must run at exact candidate head.
3. G4/G5 receipts remain strict JSON, negative results preserved, `claim_allowed=false`, no publication side effect.
4. Workflow no longer duplicates G4 numerical CLI defaults; the executor resolves them from the contract.
5. G5 exact hashes remain mandatory; G6/G8/G9/G10 remain explicit gaps until executed.
6. No writes to main, no changes to observed datasets/covariance or Supabase history.
7. Revert this branch commit only if exact baseline parity or tests fail; do not relax thresholds to force green.

## Known gaps retained

- `TOKEN_VAZIO_ADAPTIVE_RECOVERY_EXECUTOR`: recovery policy declared, but adaptive recovery runner not yet implemented.
- `TOKEN_VAZIO_G6_MODEL_FAMILY_PARITY`: sampler currently only runs LCDM/RLL; wCDM/CPL and the wider family require a separate preregistered decision/implementation.
- `TOKEN_VAZIO_CI_FAILURE_TRIAGE`: PR #1296 has multiple failed workflows and an in-progress Python test; no green combined status.
- `TOKEN_VAZIO_ALPHA_XIV_PRIVATE_AUTH`: no authenticated private AlphaXiv connector was available to this session.
- `TOKEN_VAZIO_IDENTIDADE_DERMIDE`: tool identity not resolved.
- `TOKEN_VAZIO_SUPABASE_RECEIPT_OWNER`: append-only receipt writes require verified owner and transaction semantics.
- `TOKEN_VAZIO_COMPLETE_REPOSITORY_CENSUS`: this patch is scoped to the G4 contract/runner/workflow and the existing eleven gates; not every workflow in the repository was semantically audited.

## Result boundary

This is a reproducibility and configuration-governance improvement. It is not a new posterior, better fit, faster runtime measurement, scientific confirmation, peer review, or financial valuation.

## Repository main-tree audit snapshot

The audited base is main commit `99ecccfe2e10c12e4caab635fddbe0df1639ae35` (tree `eae5cbea7b78e9c790120b82f1ce9df86c8f758b`, 4,687 entries, complete tree response). Exact paths absent from this main tree:

- `rx/orbital_perturbations_v1.py` and `rx/orbital_dynamics_v2.py`.
- `rx/event_history_v5.py` and `rx/instrument_routes_v1.py`.
- `rx/dynamic_observation_operators_v1.py`.

Existing partial assets are not equivalent substitutes: `scripts/validation/validate_orbital_state_vector_v2.py` compares Horizons state-vector angular momentum with a seed formula; `data/results/orbital_dynamics/orbital_state_vector_v2_validation.json` explicitly blocks claims and requests a longer time series, precision baseline and uncertainty model. The current flat-closure likelihood `data/pipelines/structure_d/joint_real_likelihood_flat.py` explicitly inherits growth-index and compressed-CMB approximations. `src/rll/dha_fisher.py` is a DHA modulation forecast, while `scripts/rll_sn_identifiability_diagnostics.py` is a SN fit-boundary diagnostic; neither alone is a full RLL Jacobian/Fisher identifiability gate.

The real-data master inventory further marks Planck 2018, ACT DR6, Planck PR4, SDSS/eBOSS DR16, native CLASS/CAMB RLL, robust MCMC/nested sampling and full source hashes/licenses as needed or contract-only. These rows remain open; no status is upgraded by file existence alone.


## Laboratory forward-port addendum — 2026-12-22

This implementation is being forward-ported onto `rll/lab` without rewriting the laboratory's nested-fit diagnostics or tests. The single numerical authority is the G4 contract. Bounds, canonical starts, fixed radiation, nuisance count, optimizer settings, and nested-null extra coordinates are resolved from that contract. The strict JSON receipt serializer maps only non-finite diagnostics to null, never to zero.

G4/G5 CI is split into a light PR preflight (unit, null-limit and G3 checks) and an explicit manual full run. The full run materializes the pinned Pantheon+ full STAT+SYS covariance, executes all six background models under the frozen G4 contract, then builds G5 from the exact G4 receipt. It does not include full CMB or growth; those remain blocked until perturbation closure.

No fit is performed by the PR preflight. Any manual G4/G5 execution must retain model failures, per-seed diagnostics, input hashes, and `claim_allowed=false`.

## One-shot full execution run — pending, 2026-12-22

A single, branch-scoped push workflow was added solely to execute G3 → G4 → G5 → G6/H52 in a fixed order after the PR preflight. It has read-only repository permissions, checks out the exact pushed SHA, materializes the pinned full Pantheon covariance, requires each upstream receipt to pass before continuing, preserves the H52 decision as diagnostic only, and uploads the complete evidence bundle. This temporary workflow will be removed after its terminal receipt is read back; the permanent manual-dispatch workflows remain the governed operational path.

No fitting result is asserted in this note until the workflow reaches a terminal state and its artifact/checksums are verified.
