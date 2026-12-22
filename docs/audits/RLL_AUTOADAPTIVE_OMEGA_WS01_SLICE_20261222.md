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
