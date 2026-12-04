# RLL S15 — fonte, linhagem, covariância e falsificadores (2026-11-29)

**Status:** IMPLEMENTED_LOCAL_TESTED; exact-HEAD GitHub CI: PENDING; scientific confirmation: NONE.
**Producer:** instituto-Rafael/relativity-living-light; review target: rll/lab.
**Authority:** AGENTS.md → START HERE Ω V2.2 (Drive) → CURRENT_STATE B0159 (partial) → each data producer.
**Invariants:** SOURCE != ARTIFACT != EXECUTION != EVIDENCE != CLAIM; claim_allowed=false.

## Motivation and the smallest reversible change

The repository's existing `tools/desi_dr2_vector_likelihood_adapter.py` consumed
`OBSERVABLE_ORDER.csv`, an emitted covariance CSV with `row,obs_00,...` header,
and indexed predictions, but did not verify actual index permutation or
covariance row/column ordering and positive definiteness. A silent permutation
can corrupt chi-square without raising an exception.

The S15 patch preserves the public `evaluate(...)` signature, output keys and
valid-input result; it adds fail-closed unique/contiguous observed indices,
duplicate-prediction rejection, exact covariance row/column labels,
finite/symmetric/Cholesky SPD checks and non-finite chi-square rejection.

## New lineage, not new observational input

- Source registry: `data/governance/rll_science_source_lineage_20261129_s15.json`
- Gate: `tools/ci/rll_source_overlap_gate_s15.py`
- Unit tests: `tests/test_rll_source_overlap_gate_s15.py` and
  `tests/test_rll_vector_likelihood_regression_s15.py`
- Existing CI: `.github/workflows/rll-desi-dr2-covariance-audit.yml` (additive triggers and negative control).

Lineage covers six candidate references: DESI DR2 2025 13-observable BAO,
DESI DR2 2026 Lyman-alpha AP+BAO, Pantheon+ selected files, 2026 Unite
(Pantheon+ + DES-SN5YR), NASA LAMBDA CMB catalogue, and private NOVOexport
formula provenance as an index **not observational cosmology data**.

Same-sample pairwise gate conservatively rejects standalone additions:
2025 DESI Ly-alpha BAO + 2026 full-shape Ly-alpha AP+BAO; Pantheon+
and Unite. It is not a substitute for a validated official joint covariance,
a formal de-overlap or independent cosmological likelihood. A new dataset
must stay REFERENCE_ONLY until the exact release, hash, selection, observable
order, likelihood and license are verified. NASA POWER gridded climate input
is not interchangeable with NASA LAMBDA CMB data.

## External source triage (abstract and official metadata only)

1. DESI DR2 official publications: https://data.desi.lbl.gov/doc/papers/dr2/
2. DESI DR2 BAO: https://arxiv.org/abs/2503.14738
3. DESI DR2 Ly-alpha AP/BAO 2026: https://arxiv.org/abs/2607.27410
   (abstract reports z_eff=2.33, D_H/r_d=8.600±0.066, D_M/r_d=39.32±0.33).
4. Pantheon+ repository: https://github.com/PantheonPlusSH0ES/DataRelease
5. Unite SN combination: https://arxiv.org/abs/2609.05053
6. Covariance sensitivity and shared SN samples: https://arxiv.org/abs/2611.13829
7. NASA LAMBDA data catalogue: https://lambda.gsfc.nasa.gov/product/

These sources suggest hypotheses and data gates, not validation of RLL. Independent
peer-review, statistical robustness, original license, and all cosmological model
falsifiers remain separate tasks.

## Scoped local execution and negative controls

```sh
python -m unittest -v tests.test_rll_vector_likelihood_regression_s15 tests.test_rll_source_overlap_gate_s15
python tools/ci/rll_source_overlap_gate_s15.py \
  --manifest data/governance/rll_science_source_lineage_20261129_s15.json
python tools/ci/rll_source_overlap_gate_s15.py \
  --manifest data/governance/rll_science_source_lineage_20261129_s15.json \
  --select DESI_DR2_BAO_2025_13OBS --select DESI_DR2_LYA_AP_BAO_2026
# Expected negative-control exit: 2, state=BLOCKED, no scientific claim.
```

Local scoped result before PR: 25/25 standard-library unit tests PASS,
syntax compile PASS, negative-control overlap BLOCKED with exit=2. The
baseline 2x2 correlated test retains chi2_full=4/3 and diagonal chi2=2.
These tests do NOT execute Pantheon+ full STAT+SYS, RLL-GR/CMB, the 2026
DESI numerical likelihood, a real joint covariance, nor posterior/BAO fit.

## Federation, scope, privacy and rollback

- GitHub owns the implementation, tests, workflow and exact-head CI.
- Drive START HERE is the router; CURRENT_STATE B0159 reports PARTIAL
  and B0160 requires an authorized active writer lease and checked receipt.
- Supabase `raf_private` holds selective private NOVOexport and source
  reference indices. The public GitHub registry stores **no raw conversations,
  private hashes, personal exports, DB credentials or individual records**.
- Notion is a decision pointer, not a replica of the Drive/GitHub corpus.
- No direct main/lab write, no deletion, no SQL mutation, no Slack publication.
- Rollback uses a normal Git revert or corrective append-only successor;
  re-test after rollback and preserve the original data manifests.

## Release gates

1. Exact-HEAD CI status + negative controls, source and blob readback.
2. Review this work-branch PR to rll/lab; no automatic merge.
3. Validate official numerical 2026 release/covariance and likelihood
   independence before any combined fit.
4. Run same-data ΛCDM, wCDM, CPL and RLL-BG baselines with E(0)=1 and
   sound-horizon/covariance assumptions, report AICc/BIC and marginal
   posterior/evidence uncertainty transparently.
5. Growth/CMB inference stays TOKEN_VAZIO until perturbation/recombination
   implementation and independent verification, even if background CI passes.

**R3:** F_ok=structural protection locally tested; F_gap=exact-head CI,
source release/covariance verification, independent scientific fitting;
F_next=run PR CI, review and reconcile source-bound likelihoods.
