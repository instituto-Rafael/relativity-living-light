# RLL integration ancestry and Android Gradle forward-port receipt

**Date:** 2026-12-22  
**State:** PROPOSED — pending PR checks and merge  
**Scope:** branch ancestry reconciliation and one pinned Android build-tool dependency update.

## Frozen references

- `rll/lab` before this feature: `5f4cd92f04a12e597601fd63536057261b91b172`
- Gradle 6.5.0 forward-port branch head: `6d2205cf71c9752389d5f3d8500f3ebbb5124c56`
- `rll/integration`: `92556e1aae54132da2a340108087559f4971e2a2`
- Common ancestor: `9d1e8cabc1eae7a5044ccbd604cbc3e6f662453a`

## Ancestry evidence

- Common ancestor to integration: 8 commits ahead, zero changed files.
- Integration tree equals common-ancestor tree: `4db72fa980adf841b097bbde7b586545c9846726`.
- Common ancestor to lab before this feature: 64 commits ahead; lab's work remains the preserved first-parent history.
- The integration-only commits add no file-tree delta; the two-parent commit can preserve ancestry without overlaying conflicting source changes.

## Android dependency delta

- `.github/workflows/android-build.yml`: `gradle/actions/setup-gradle` pinned to v6.5.0 at SHA `e8fca55a592a1b6a1217db26eec54c8faaf5aceb`.
- `tests/test_rll_android_ci_merge_no_regression.py`: assertion updated to the same SHA.
- Exactly two insertions and two deletions across those two files.
- JDK, Android SDK/NDK, Gradle wrapper, workflow permissions, release-signing conditions and artifact receipt logic remain unchanged.

## Merge commit structure

The proposed two-parent commit uses:
1. First parent: the Gradle forward-port head `6d2205cf71c9752389d5f3d8500f3ebbb5124c56`, already based on current `rll/lab`.
2. Second parent: `rll/integration` head `92556e1aae54132da2a340108087559f4971e2a2`.
3. Tree: the Gradle forward-port tree plus this governance receipt.

The feature PR's intended visible diff against `rll/lab` is exactly three files: the Android workflow, its matching regression test, and this receipt. The two-parent commit must be merged with the GitHub **merge** method, not squash or rebase, to retain ancestry.

## Invariants

No cosmological model equations, parameter vectors, priors, likelihoods, data, covariance, optimizer policy, scientific tolerance, negative result or claim boundary is changed. This receipt documents Git lineage and the Android action pin only. All exact-head tests and maturity checks remain required before merge.