# RLL integration ancestry synchronization receipt

**Date:** 2026-12-22  
**State:** PROPOSED — pending PR checks and merge  
**Scope:** Git ancestry synchronization only; no scientific or model claim.

## Frozen references

| Ref | Commit |
|---|---|
| `rll/lab` before synchronization | `4ead894fd8af1dd6a0686a12c3401297994ef253` |
| `rll/integration` before synchronization | `92556e1aae54132da2a340108087559f4971e2a2` |
| Common ancestor | `9d1e8cabc1eae7a5044ccbd604cbc3e6f662453a` |

## Three-way comparison

- The common ancestor to `rll/integration` comparison is 8 commits ahead and reports **zero changed files**.
- The Git tree SHA for the common ancestor and the current `rll/integration` head is identical: `4db72fa980adf841b097bbde7b586545c9846726`.
- The common ancestor to `rll/lab` comparison is 63 commits ahead and reports 62 changed files.
- The current `rll/lab` tree SHA is `4ba5f03d6de448a2d6d16b2ef42af864d5568cbf`.

Thus, the 8 commits exclusive to `rll/integration` carry ancestry/merge history but no file-tree delta relative to the common ancestor. No integration-side source, workflow, data or test edits need to be overlaid onto the lab tree.

## Intended merge commit

The synchronization commit is constructed with:
1. First parent: the frozen `rll/lab` head above.
2. Second parent: the frozen `rll/integration` head above.
3. Tree: the existing `rll/lab` tree plus this receipt file.

This preserves both histories and the full lab tree. The synchronization must enter `rll/lab` only through the governed `feature/* → rll/lab` pull-request path, with exact-head checks passing.

## Invariants

- No source code, numerical tolerance, data, covariance, likelihood, prior, parameter bound, optimizer policy or scientific result is changed by this ancestry-only synchronization.
- Existing negative numerical/model-comparison results remain untouched.
- No change to `claim_allowed` or scientific-confirmation boundaries is made.
- This receipt records Git ancestry evidence only; it is not a scientific validation or promotion approval.

## Completion condition

Update this record's state only after the synchronization PR is merged and the resulting branch ancestry and tree are re-verified.