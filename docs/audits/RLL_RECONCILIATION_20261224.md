# RLL reconciliation snapshot — 2026-12-24

Status: `RECONCILIATION_EVIDENCED_SCOPED / SCIENTIFIC_CLOSURE_BLOCKED`

- Repository authority: [instituto-Rafael/relativity-living-light](https://github.com/instituto-Rafael/relativity-living-light).
- Base: `rll/lab` at `326081820cb7f2ec19e21e7b690b5a8de59ac12a`.
- Notion canonical record: [RLL reconciliation and scientific closure](https://app.notion.com/43eef414052281268812cc03904a561b).
- Supabase append-only receipt: `MU-RLL-RECONCILIATION-20261224-S1`, seq `664`, SHA-256 `e6df9aafb062c4c36eb9345814f5399a2bac10f868b4c3b1ce73d2222836d0b5`.
- Parent continuity receipt: `MU-RLL-PR1295-MERGE-20261222-S11`, SHA-256 `48904e678ebcec9ce998622d7939c6e237989f4461a154572de669edb216cdd3`.

## Exact refs observed

| Ref | SHA |
|---|---|
| `main` | `99ecccfe2e10c12e4caab635fddbe0df1639ae35` |
| `rll/lab` | `326081820cb7f2ec19e21e7b690b5a8de59ac12a` |
| `rll/integration` | `aa11bcefd5968384fe961f4754621b830714668e` |
| `rll/release` | `4ea9aadbe421d13138e019e7c0c1555badce9c8d` |

## Topology decisions

- `main` and `rll/lab` diverge: lab has 1,139 exclusive commits; main has 1,401; merge base `c5d1f5b4ef249f7b59043ae1325b4d7a0d6637a1`. No direct merge.
- PR [#1300](https://github.com/instituto-Rafael/relativity-living-light/pull/1300) promoted lab to integration on 2026-12-22 19:51:45Z. Integration is one merge commit ahead of lab.
- Integration and release diverge: integration has 78 exclusive commits and release has 2. No release promotion until those commits are reconciled through the governed route.
- PR #1296 is a main-based audit candidate. Its Python and workflow-contract checks pass at the observed HEAD, but Branch Maturity, Governance Quality and Transit Tower fail; no reviews are submitted. The main inventory value 136 is not portable to lab, whose observed contract declares 128.
- No branch protection was bypassed; this audit branch starts from lab and proposes documentation only.

## CI and science gates

- [Lab G4/G5 run 51152439117](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/51152439117): preflight SUCCESS; `g4-g5` SKIPPED. No fit executed in that run.
- [Main orchestrator 51482907422](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/51482907422): orchestrator job SUCCESS; selected IML and book pipelines SKIPPED.
- [Main auto-hotfix 51459916721](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/51459916721): FAIL_CLOSED due to `WF_COUNT_MISMATCH` (contract 135 vs discovered 136); focused tests 23 PASS / 2 FAIL; runtime ingestion succeeded.
- G5's latest hash-bound manifest and G6's preregistered posterior convergence are not verified as executed.
- Six observational instrument routes (RV, TRANSIT, ASTROMETRY, PLASMA, LENS, SPECTRUM) remain `ingestion=NOT_RUN` and `likelihood_binding=false`.

## Historical numerical artifact — not a fresh G4 receipt

[results/structure_d/joint_real_likelihood.csv](https://github.com/instituto-Rafael/relativity-living-light/blob/rll/lab/results/structure_d/joint_real_likelihood.csv) contains N=64 and reports `Omega_s0=0` for RLL; Δχ²(RLL−ΛCDM)=+0.006285, ΔAICc(RLL−ΛCDM)=+7.589984, and ΔAICc(RLL−CPL)=+33.4585. These numbers are limited to that artifact and are not a new G4/G5 execution or evidence of physical preference.

## Typed gaps

- `TOKEN_VAZIO_CURRENT_G4_RECEIPT`
- `TOKEN_VAZIO_CURRENT_G5_MANIFEST`
- `TOKEN_VAZIO_CURRENT_G6_POSTERIOR`
- `TOKEN_VAZIO_FULL_COVARIANCE_PROVENANCE`
- `TOKEN_VAZIO_OPERATOR_INGESTION`
- `TOKEN_VAZIO_INDEPENDENT_REPLICATION`
- `TOKEN_VAZIO_RELEASE_RECONCILIATION`
- `TOKEN_VAZIO_HUMAN_REVIEW_FOR_PR1296`

These are unknowns, not zeroes, false values, or successful gates.

## Falsifiers

Keep promotion and scientific claims blocked if any required stage is skipped; any data/executor/selection/covariance hash is missing or mismatched; a required comparator is absent; model-specific data selection is unexplained; MCMC or nested sampling fails preregistered convergence/stability; an operator remains NOT_RUN while end-to-end ingestion is claimed; or independent replication/review is absent.

## R3

- **F_ok:** producer and exact refs identified; branch DAG compared; lab→integration promotion verified; CI failures and skips separated; typed gaps recorded; Supabase receipt 664 read back with parent hash.
- **F_gap:** scientific closure blocked; release divergent; current G4/G5/G6 evidence incomplete; operator ingestion not executed; independent replication absent.
- **F_next:** reconcile release; execute exact-head G4 and bind G5 to verified full covariance hashes; execute G6 with preregistered convergence and prior sensitivity; then complete operator ingestion and independent replication.

`claim_allowed=false` · `scientific_confirmation=false` · `publication_ready=false` · `merge_allowed=false`.

No data, covariance, priors, bounds, likelihood, physical parameters, main, release, branch protection, or ACL were changed. This file is an audit record, not a scientific certification.
