# RLL CMB observation-count candidate — 2027-01-01

EVENT `MU-RLL-CMB-OBSERVABLE-COUNT-20270101-S2`

BASE `rll/lab@dd29340543f76ca086a0e5b28273a6f09398fcf9`

ROUTE `work/rll-cmb-observable-count-20270101 → rll/lab`

SOURCE `data/pipelines/structure_d/joint_real_likelihood.py` and `joint_real_likelihood_flat.py`

TESTS `tests/test_joint_cmb_observation_count.py`

AUDIT `docs/research/RLL_CMB_OBSERVATION_COUNT_RECONCILIATION_20270101.md`

RECEIPT `receipts/RLL_CMB_OBSERVATION_COUNT_20270101_S2.json`

RECEIPT_SHA256 `960bf1c05ed117f1c8a7dc24464f8f83ba91feb57ae5e7b497b4e6ef071241f2`

PREDECESSOR `RLL-READONLY-AUDIT-20270101-S1`; receipt SHA-256 `393b10465247c7d097e6d61c6029ba1bb0ad16e717bf043d34be86e9fd24034a`

STATE `TESTED_LOCAL_SCOPED`; regression 155 passed. Optimizer/scanner/output substitutes are explicit in tests; no real fit or full-runner proof.

CLAIM_ALLOWED `false`; MERGE_ALLOWED `false` pending remote checks and explicit approval of the final commit.

GAPS legacy scanner definition, six science preflight flags, remote CI, branch-lineage and license reconciliation.

NEXT review candidate and remote checks; obtain commit-specific approval. This pointer covers only this candidate, not a global CURRENT_STATE promotion.

ROLLBACK leave draft unmerged or use reviewed successor/revert after authorized integration; preserve receipts and historical outputs.
