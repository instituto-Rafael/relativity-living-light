# Academic governance reconciliation — execution receipt

Source HEAD: `8be1036c2b0f98d9330898bc01b13f718580d96e`. PR #1296. claim_allowed=false.

## Observed execution

- [Run 51500092488](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/51500092488), job 159156331195: success; log 2026-12-24T03:24:49.5349950Z: Ran 3 tests in 0.002s; OK.
- [Run 51500087073](https://github.com/instituto-Rafael/relativity-living-light/actions/runs/51500087073), job 159156306992: success; log 2026-12-24T03:25:28.5690019Z: Ran 3 tests in 0.002s; OK.
- Both jobs report success for wrapper regression, integrated audit, ablation generator, six outcome statuses, policy checksums and artifact upload.
- Test blob: 27ae24d9238adaee839b6846f52e89302ec6f3c8. Workflow blob: 00973681b56fa72a390f73d3edc026ba55761091.

## Typed remaining gaps

| ID | State | Evidence / exit criterion |
|---|---|---|
| G01 | PASS_SCOPED | Three wrapper tests in two jobs; mocked subprocess contract only |
| G02 | NOT_MEASURED | Frozen-input baseline/candidate output and runtime equivalence |
| G03 | BLOCKED_ROUTE | Branch maturity run 51500092538 and Transit Tower 51500092572 failed; reconcile onto permitted ancestry without bulk transfer |
| G04 | FAILED_UNRESOLVED | Governance quality run 51500092522; inspect exact failure |
| G05 | FAILED_UNRESOLVED | Dashboard 51500085104, Android 51500083405, Gradle 51500080834 |
| G06 | INCOMPLETE | ACT materialization, formulas and Python tests not terminal in observed snapshot |
| G07 | UNKNOWN | Provider enforcement and independent review not verified |

No scientific promotion, merge, threshold change or deletion. This receipt describes the predecessor SHA, not CI on the receipt commit. Preserve original audit and correct by successor. Rollback: revert only this documentation commit if necessary.
