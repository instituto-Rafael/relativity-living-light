# CMB observation-count reconciliation — 2027-01-01

State: `TESTED_LOCAL_SCOPED`; `claim_allowed=false`; merge awaits checks and explicit approval of the final commit.

## Problem and correction

At `rll/lab@dd29340543f76ca086a0e5b28273a6f09398fcf9`, the legacy and flat-closure joint pipelines both add two to the number of non-CMB observations. The committed CMB covariance path actually evaluates three components, `[R, la, ob_h2]`. With current input sizes (28 H(z), 13 BAO, 16 growth), both pipelines therefore report 59 instead of 60 observations. This affects `dof`, AICc and BIC, without changing the fitted likelihood itself.

Commit `fcf4b5c1cd0bfa1b18e0ae2cac6e9f2defe7065b` already corrected the full-CMB case in `main`. This change derives from that correction, preserving the two-component diagonal fallback supported by the current implementation.

The shared selector `_cmb_observation_count` now governs the covariance branch, reported N, and the legacy covariance-mode metadata. It returns three only for a non-null covariance with the canonical parameter order; otherwise it preserves the existing diagonal path with two. The flat successor uses the same selector. This does not introduce new covariance validation or change the old fallback policy.

## Reproduction and non-regression

The added orchestration tests use real committed input tables and deliberately synthetic optimizer outputs; writes and the scanner boundary are replaced by in-memory test fixtures. They are accounting tests, not cosmological fits.

- Existing targeted suite before the change: 26 passing tests.
- Stable reproducer before the change: 32 passed, 4 failed. Two failures demonstrate N=59 versus 60; two demonstrate inaccurate full-covariance metadata for missing or reordered parameter metadata.
- Same tests after the change: 36 passed.
- Broader regression: 155 passed across 18 files, including output-stem protection, covariance checks, flat closure, evidence scanning, interpretation and claim boundaries.
- Environment: Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, pandas 2.2.3, pytest 9.2.0. One unrelated dependency deprecation warning occurred.

Historical `results/structure_d/joint_real_likelihood.json` remains byte-identical:

`9ebb44cc5f9f7f6be6b9d149b03e3cdb2f7a44cac60c57881b9c5e657b4107ec`.

No historical scientific output or input table was regenerated. The source preflight still reports all six original scientific flags. Passing software tests does not clear those flags.

## Separate residual discovered during reproduction

The legacy runner calls `_run_evidence_scan` without defining or importing that name. The reference exists in both observed `main` and `rll/lab`. The new accounting tests explicitly isolate this boundary with `raising=False`; they do not validate successful execution of an actual fit through that runner. A production scanner repair requires its own focused reproduction and review. This residual must remain visible before any full-pipeline or scientific claim.

The first new-test attempt failed in fixture setup because of that missing name. Its results are preserved separately from the stable 32-pass/4-fail baseline; setup errors are not evidence that the N correction worked.

## Branch provenance and remaining promotion gate

An independent local `git merge-tree -z --write-tree` replay against the observed `main` found 67 conflict paths for each of lab, integration and release: 43 add/add and 24 modify/modify. The lab stage blobs and all path sets match the supplied audit CSV exactly. No conflict was resolved or merged by this change. The histories contain 1,401 main-only and 1,227 lab-only commits.

This candidate follows `work → rll/lab`. It does not reconcile or promote the broader `lab → integration → release → main` divergence, and it does not reopen the closed, unmerged PR #1331.

## License review

Observed metadata remain inconsistent: `pyproject.toml` declares MIT, `data/CITATION.cff` declares CC-BY-SA-4.0, the lab root notice is RAFCODE-Φ, and the main root notice separates scholarly content from software. This patch imports no third-party implementation and changes no license, citation, authorship or dependency declaration. Any repository-wide reconciliation remains an explicit owner decision; this receipt does not select or certify a license.

## Acceptance and rollback

Acceptance for the scoped code change requires review of this diff, successful required checks on the final commit, unchanged historical outputs and explicit human approval of that commit. Required checks observed for lab are `Branch maturity gate V2`, `Evolutionary semantic branch maturity gate` and `test`; their local configuration is not a substitute for their remote execution.

Rollback before merge: leave the draft unmerged. After any authorized merge, use a reviewed successor/revert commit; retain this receipt and historical results. No reset, history rewrite, ruleset modification, or broad branch adoption is part of the patch.

## R3

F_ok: N follows the active CMB dimension in both pipelines; targeted regression passed; historical bytes preserved; conflict census reproduced.

F_gap: remote CI and final approval; missing legacy scanner; six scientific preflight flags; canonical fit provenance; branch divergence and license reconciliation.

F_next: review the exact candidate, read its remote checks, and obtain explicit commit-specific approval before any merge. Repair the legacy scanner separately before claiming a successful end-to-end fit.
