# RLL — Modern literature integration gates (2026-12-19)

Status: PROPOSED / NOT EXECUTED. claim_allowed=false. This note does not assert a new cosmological result or CI PASS.

## Evidence and sources
- [DESI phase transitions, arXiv:2612.27368](https://arxiv.org/abs/2612.27368): hypothesis generation for future transition and C08 regularity.
- [Multi-probe consistency, arXiv:2612.04947](https://arxiv.org/abs/2612.04947): separate expansion, growth, geometric observables.
- [Covariance sensitivity, arXiv:2611.13829](https://arxiv.org/abs/2611.13829): covariance rescaling and cross-survey correlations.
- [Relative baryon-CDM perturbations, arXiv:2609.10794](https://arxiv.org/abs/2609.10794): independent perturbation-mode falsifier.
- [VCDM alternative-model comparison, arXiv:2611.16407v2](https://arxiv.org/abs/2611.16407v2): De Felice et al., *Minimal vacuum histories beyond ΛCDM: model comparison within VCDM* (13 Nov 2026). Compares F42, Ag and Qui using CMB, DESI DR2 and optionally DESY5; reports no robust Bayesian evidence preference among these alternatives. This is a methodological comparison, not evidence validating RLL.

These are literature leads, not independently reproduced RLL evidence. Confirm original manuscripts, versions, licenses, dataset overlap and methodological comparability before any physical inference.

## Scoped integration matrix (each independently merge-gated)

| Candidate | Existing producer path to inspect | Minimal implementation | Negative / acceptance test | Merge status |
|---|---|---|---|---|
| Covariance robustness | .github/workflows/rll-desi-dr2-covariance-audit.yml; pantheon-covariance-materialization.yml | independent covariance perturbation and cross-survey correlation sensitivity receipt | invalid/non-positive-definite covariance must fail closed; fitted likelihood must be recomputed | BLOCKED: baseline + checks unknown |
| Model comparison | real-data-complete-execution.yml; desi-dr2-bao-validation.yml | same dataset, likelihood, nuisance parameter profiling, explicit N and k, AICc/BIC and optionally Bayesian evidence | refuse AICc if N <= k+1, or absent model-specific maximum likelihood; preserve negative preference | BLOCKED: fitted outputs unknown |
| Expansion/growth consistency | class-camb-baseline-crosscheck.yml; tests/ | compare H(z), distance ratios and f sigma8 for identical conventions | gauge, units and normalization mismatches fail; check background vs growth consistency | BLOCKED: test run unknown |
| C08 future transition | producer C08 test location to resolve | regularity and stability sweep across future transition, initial conditions and numerical resolution | detect singularities, discontinuities and nonconvergence; do not equate crossing detection with physical regularity | BLOCKED: test run unknown |
| Relative baryon-CDM modes | class-camb-baseline-crosscheck.yml | isolate baryon-CDM relative density/velocity modes in perturbation predictions | baseline and null-mode control; no false attribution to dark energy | BLOCKED: model integration unknown |

## Git divergence and non-regression
On 2026-12-19, compare main...rll/lab reported diverged, 1085 commits ahead and 1401 behind. Do not merge the entire branch. Select minimal code deltas into independent branches with exact head SHA, negative tests, workflow status, review and rollback receipts. Re-run comparison at merge time.

## Merge acceptance
1. Identify authoritative producer and current source HEAD; no blind cherry-picks.
2. Cite source, license, baseline, dependencies and unchanged negative evidence.
3. Reproduce local test plus CI, verify check runs and independent review where required.
4. Confirm rulesets/branch protection, mergeability and exact expected head SHA.
5. Merge only scoped PASS, then read back resulting main commit, tests and receipt.

F_ok: literature leads and implementation gates documented.
F_gap: actual source inspections, likelihood fits, PR reviews and CI results not performed in this documentation-only delta.
F_next: audit covariance producer first, implement the smallest falsifier and open a separate test-backed PR.
