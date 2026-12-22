# RLL AutoAdaptive Ω — WS01 numerical recovery slice

Date: 2026-12-22
Base SHA: 43d6fd6e6e9de870c19c8802bdb0c909ef01c81b
Branch: audit/rll-autoadaptive-ws01-20261222-v1
Status before CI: IMPLEMENTED_CANDIDATE_NOT_YET_EXECUTED
Scientific claim: claim_allowed=false

## Implemented candidate

This slice adds a deterministic, fail-closed numerical-resolution recovery runner for the existing preregistered WS01 distance-integration gate. It reuses the exact frozen cosmological vectors, model labels, redshift grid, radiation value and original tolerance contract. The only adaptive control is the quadrature resolution ladder: 4096 → 8192 → 16384 → 32768 → 65536 fine Simpson steps; coarse comparison is N/2 and trapezoid reference is 4N.

The runner stops on the first level where every declared comparison across the complete 33-row model/redshift grid satisfies the original tolerance:
abs(candidate-reference) <= 0.001 Mpc + 1e-6 * abs(reference).
The tolerance is imported from the preregistered source contract; it is never learned or modified from observations. Each level's failure count and maximum discrepancies are retained. The final receipt hashes the source contract, policy and executor.

## Why this can diagnose WS01

The existing baseline compares Simpson integration in log1p(z) to Simpson in direct z, and a log1p trapezoid reference. The methods use distinct transformed integrands and finite grids. Increasing resolution tests whether the observed disagreement decays as a discretization effect. If the maximum resolution still fails, the receipt remains FAIL and the next debugging step is integrand/domain analysis; no threshold change is authorized.

## Not included / not claimed

- No adaptive changes to cosmological parameters, priors, data selection, covariance, likelihood, model family, or physical assumptions.
- No posterior sampling or automatic parameter fitting.
- No CLASS/CAMB perturbation/growth closure.
- No license reconciliation, independent replication, paper submission, or scientific confirmation.
- The recovery execution is not yet observed from this GitHub branch. Candidate code/tests must pass exact-head CI before reporting an execution receipt.

## Next controlled stages

1. Run candidate CI and recovery executor; inspect exact receipt and all resolution levels.
2. If numerical recovery passes, freeze integration mode and rerun G4/G5/G6 on immutable hashes; keep claim_allowed=false.
3. If recovery remains FAIL, use the full failing-row receipt to isolate integrand behavior; change implementation only in a separately reviewed branch and retain the negative receipt.
4. Separately preregister statistical adaptivity for MCMC/nested sampling (ESS, R-hat, logZ stability) with fixed priors and stopping rules; this is not the same as changing fit parameters.
5. Perturbation and growth models require model-specific equations and CLASS/CAMB benchmarks before CMB or RSD claims.


## Exact-head execution and reconciliation follow-up — 2026-12-22

The first exact-head CI execution on commit `df2e06d716978c80539bc50c360d91dc05ecf668` produced a successful adaptive recovery receipt. The 4,096-step rung failed the frozen comparison (maximum relative fine-vs-direct discrepancy (1.530850273969348\times10^{-5})); the 8,192-step rung passed all 33 rows (maximum relative fine-vs-direct discrepancy (8.872395671702036\times10^{-7}), fine-vs-trapezoid (6.800937563333012\times10^{-10})). The frozen tolerance remained (rtol=10^{-6}), (atol=0.001\,Mpc). The receipt reported `claim_allowed=false` and `tolerance_changed=false`.

That same CI run exposed a second, legitimate integration problem: the governance workflow still invoked the older fixed-4,096-step executor, which failed with the same comparison discrepancy. The canonical WS01 runner and tests have now been revised to consume the preregistered adaptive executor, while the adaptive ladder's first rung is required to match the original contract exactly (coarse 1,024; fine 4,096; reference trapezoid 16,384). Only after that baseline rung may the declared ladder advance. This follow-up has not yet been validated by exact-head CI.

The full repository Python test workflow passed on the earlier exact head, but the governance quality gate, branch-maturity gate and dependent transit promotion remained blocked. The branch gate reported `INVALID_BRANCH_TRANSITION` because `main` accepts only `rll/release` branches. No branch promotion or merge was performed. The governance receipt separately retains missing full covariance, likelihood parity, robust inference, perturbation/growth closure, source-rights completion and independent replication as open gates.
