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
