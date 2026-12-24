# RLL AutoAdaptive Ω — WS01 numerical recovery slice

Date: 2026-12-22
Base SHA: 43d6fd6e6e9de870c19c8802bdb0c909ef01c81b
Branch: audit/rll-autoadaptive-ws01-20261222-v1
Initial state before CI: IMPLEMENTED_CANDIDATE_NOT_YET_EXECUTED
Scientific claim: claim_allowed=false

## Implemented candidate

This slice adds a deterministic, fail-closed numerical-resolution recovery runner for the existing preregistered WS01 distance-integration gate. It reuses the exact frozen cosmological vectors, model labels, redshift grid, radiation value and original tolerance contract. The only adaptive control is the quadrature resolution ladder: 4096 → 8192 → 16384 → 32768 → 65536 fine Simpson steps; coarse comparison is N/2 and trapezoid reference is 4N.

The runner stops on the first level where every declared comparison across the complete 33-row model/redshift grid satisfies the original tolerance:

`abs(candidate-reference) <= 0.001 Mpc + 1e-6 * abs(reference)`.

The tolerance is imported from the preregistered source contract; it is never learned or modified from observations. Each level's failure count and maximum discrepancies are retained. The final receipt hashes the source contract, policy and executor.

## Why this can diagnose WS01

The existing baseline compares Simpson integration in log1p(z) to Simpson in direct z, and a log1p trapezoid reference. The methods use distinct transformed integrands and finite grids. Increasing resolution tests whether the observed disagreement decays as a discretization effect. If the maximum resolution still fails, the receipt remains FAIL and the next debugging step is integrand/domain analysis; no threshold change is authorized.

## Not included / not claimed

- No adaptive changes to cosmological parameters, priors, data selection, covariance, likelihood, model family, or physical assumptions.
- No posterior sampling or automatic parameter fitting.
- No CLASS/CAMB perturbation/growth closure.
- No license reconciliation, independent replication, paper submission, or scientific confirmation.
- A passing integration check does not establish physical validity or model preference.

## Next controlled stages

1. Run candidate CI and recovery executor; inspect exact receipt and all resolution levels.
2. If numerical recovery passes, freeze integration mode and rerun G4/G5/G6 on immutable hashes; keep claim_allowed=false.
3. If recovery remains FAIL, use the full failing-row receipt to isolate integrand behavior; change implementation only in a separately reviewed branch and retain the negative receipt.
4. Separately preregister statistical adaptivity for MCMC/nested sampling (ESS, R-hat, logZ stability) with fixed priors and stopping rules; this is not the same as changing fit parameters.
5. Perturbation and growth models require model-specific equations and CLASS/CAMB benchmarks before CMB or RSD claims.

## Evidence already observed — merge-ref run, not exact-head proof

The PR CI run 51054298322 successfully executed the adaptive numerical recovery for the 33-row grid. Its receipt reported:
- 4096-step rung: 3 preregistered failures;
- 8192-step rung: 0 failures;
- original tolerance unchanged: `rtol=1e-6`, `atol=0.001 Mpc`;
- `claim_allowed=false`, `scientific_confirmation=false`, and no parameter fit.

The latest job log was inspected. It fetched and checked out merge ref `c7b8509b733da4abb4cb37f2685d2ccd8c765c9b` (`refs/remotes/pull/1298/merge`), not PR head `0f06c7dab4cd4f3e5a25c496b4ca2fb4e7755f68`. Therefore that successful run is merge-ref validation only. It must not be described as exact-head CI. The Branch Maturity and Transit Tower checks correctly blocked the `audit/*` → `main` route with `INVALID_BRANCH_TRANSITION`; the PR remains draft and unmerged.

## Append-only correction — exact-head and receipt-v2 controls

The workflow and runner have now been updated on this branch, with exact-head execution still pending:
- PR events explicitly check out `${{ github.event.pull_request.head.sha }}`; workflow-dispatch runs use `${{ github.sha }}`.
- A shell assertion compares `git rev-parse HEAD` with the expected immutable SHA and fails closed on mismatch.
- Receipt v2 preserves every failed `model`, `z` and `failed_checks` entry for every tested resolution rung, along with a canonical SHA-256 digest of that failure list.
- Receipt v2 is written to a new filename, leaving previously uploaded v1 artifacts untouched.
- The workflow asserts that each rung's failure count equals the number of preserved failure details and that the final rung is internally consistent.
- Unit tests cover deterministic failure-detail serialization/digest and empty failure detail for a passing rung.

These edits do not change the numerical method, data, model vectors, redshift grid, covariance, likelihood, priors, parameter count, tolerance, or claim policy. They have not yet received a new CI run and are not yet validated.

## R3

**F_ok:** The 8192-step rung passed the previously declared numerical comparisons for all 33 rows in the recorded merge-ref execution. The original tolerance was retained; the prior negative 4096-step result is preserved.

**F_gap:** Exact-head CI of the corrected workflow; full Python suite terminal receipt on the latest head; branch-topology promotion; complete covariance/likelihood parity; robust posterior inference; perturbation/growth closure; source-rights completion; independent replication.

**F_next:** Require a new run whose log proves the checked-out SHA equals the immutable PR head; inspect its v2 receipt and checksums; only then consider the next authorized branch-promotion edge. No direct merge to main is authorized by this document.


## Exact-head verification receipt — 2026-12-22, run 51055666988

The corrected workflow has now completed on the immutable PR head:

- PR head and checked-out SHA: `529884bfb31f11471c60eef668fc8e5908ec47a2`; the job log prints the same value for `checked_out_sha` and `EXPECTED_SHA`.
- Workflow run: `51055666988`, job `157638742221`, conclusion `success`.
- Receipt v2 state: `PASS_ADAPTIVE_NUMERICAL_RECOVERY`, with all 33 declared model/redshift rows evaluated.
- The 4096-step rung retained exactly three failures: `LCDM`, `RLL_NULL`, and `RLL_PROBE`, each at (z=1100), each failing only `fine_vs_direct_z_simpson`. The failure details are preserved with SHA-256 `77edd68be05c3716ad50a7b433129ca8ef2c4223ae6c583b8ad94ea43b5a5f95`.
- The 8192-step rung has zero failures. Maximum relative fine-vs-direct difference is (8.872395671702036\times10^{-7}); fine-vs-trapezoid is (6.800937563333012\times10^{-10}).
- Frozen tolerance remains `rtol=1e-6`, `atol=0.001 Mpc`. No fit was performed. `claim_allowed=false`; `scientific_confirmation=false`.
- Uploaded artifact: `rll-ws01-adaptive-recovery-v2-51055666988.zip`, ID `17544713154`. Executor SHA-256: `aa1148c66689ac123699ff77e4a056df9bd0df4dd891c4c3c5bc33e366e14765`.

This supersedes the earlier pending-exact-head statements above for the corrected candidate. It does **not** supersede the earlier merge-ref observation; both records are retained. The result closes only the exact-head numerical integration gate.

## Remaining integration and promotion boundary

The PR's available pull-request-triggered scoped checks were observed as completed successfully, including the WS01 recovery, governance quality, claim-boundary, convention, inventory, formula artifacts, YAML audit and reference materialization checks. This is not a full posterior or end-to-end scientific certification.

Separate push-triggered workflows on the same branch also reported failures in `.github/workflows/android-build.yml` and `.github/workflows/dashboard-ux-compilation.yml`. A dependency-submission job log also reports that the repository root could not be validated as a Gradle project because `gradle/wrapper/gradle-wrapper.jar` was unavailable. These are not WS01 numerical failures, but they remain visible CI findings and should not be silently marked PASS.

The stacked PR #1297 remains a draft based directly on `main`, and the earlier Branch Maturity/Transit Tower results blocked that direct promotion route. PR #1298 also remains draft/unmerged. No branch topology, merge policy or scientific claim boundary was bypassed.

**Current decision:** `PASS_EXACT_HEAD_WS01_NUMERICAL_RECOVERY`; `claim_allowed=false`; `PROMOTION_PENDING_AUTHORIZED_BRANCH_TOPOLOGY_AND_REMAINING_SCIENTIFIC_GATES`.


## Forward-port to the canonical lab route — 2026-12-22

This document's preceding CI observations are historical and retained. The implementation has been forward-ported onto a new non-protected work branch based on the observed `rll/lab` commit `edce40b2b088eddee143484340bb982b3fbbb24f`, rather than retargeting the main-derived stacked PR.

- New branch: `work/rll-safe-gates-forwardport-20261222`.
- WS01 v2 uses explicit immutable-head checkout and row-level failure details.
- G4 numerical parameters, starts, fixed constants, nuisance count, and optimizer controls now derive from the G4 contract; existing laboratory nested-fit checks and tests are retained.
- G4/G5 has a lightweight PR preflight and a separate manual full run. The full run materializes the pinned full Pantheon STAT+SYS covariance before fitting and freezes the exact G5 manifest.
- G6/H52 is a separate fail-closed manual diagnostic with PR smoke tests. Its fixed-shape controls are checked against G4's canonical RLL start; no H52 result is promoted before fresh G4/G5 hashes are generated.
- Workflows use read-only GitHub permissions, exact-head checkout for PR validation, immutable tolerance, and `claim_allowed=false`.
- This forward-port does not rewrite the historical PRs, modify `main`, or bypass the lab → integration → release → main maturity chain.

Current state at this documentation commit: `IMPLEMENTED_CANDIDATE; exact-head CI pending`. G4/G5 model fitting, G6/H52 posterior execution and branch maturity are not marked complete until terminal artifacts are read back.


## Non-regression correction — retain the historical WS01 V1 negative control

The governance quality gate exposed a path-compatibility requirement: `tools/rll_ws01_distance_integration_tolerance.py` and `tests/test_rll_ws01_distance_integration_tolerance.py` are the historical fixed-resolution V1 negative control. They remain at their original paths and contents so the predecessor failure can still be reproduced. The adaptive wrapper and tests are separate successor paths:
- `tools/rll_ws01_distance_integration_tolerance_adaptive.py`
- `tests/test_rll_ws01_distance_integration_tolerance_adaptive.py`

The adaptive workflow invokes both the predecessor and successor suites. The V1 expected failure is evidence to preserve, not an error to erase; the adaptive V2 pass does not rewrite it.
