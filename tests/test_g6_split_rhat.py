"""Adversarial G6 split-Rhat regression; synthetic, no physical claim."""
import numpy as np
import pytest
from tools.run_g6_canonical_inference import _split_rhat


def test_shared_temporal_drift_cannot_hide_behind_equal_ensemble_means():
    eps = np.linspace(-0.2, 0.2, 50)
    sample = np.concatenate((-10 + eps, 10 + eps))[:, None]
    chains = [sample.copy() for _ in range(4)]
    assert np.sqrt(1.0 - 1.0 / len(sample)) < 1.1  # ordinary unsplit diagnostic
    assert _split_rhat(chains)[0] > 10.0


def test_stationary_ensembles_and_multiple_dimensions():
    rng = np.random.default_rng(20261204)
    chains = [rng.normal(size=(200, 16, 2)) for _ in range(4)]
    assert all(0.95 < x < 1.10 for x in _split_rhat(chains))


def test_split_before_pooling_walkers_and_drop_middle_step():
    a = np.array([[-2., -1.], [-1., 0.], [999., 999.],
                  [1., 2.], [2., 3.]])[:, :, None]
    b = a + 0.125
    halves = [c[sl].reshape(-1) for c in (a, b)
              for sl in (slice(0, 2), slice(3, 5))]
    n = len(halves[0])
    w = sum(np.var(h, ddof=1) for h in halves) / len(halves)
    between = n * np.var([np.mean(h) for h in halves], ddof=1)
    expected = np.sqrt(((n-1)/n*w+between/n)/w)
    assert _split_rhat([a, b])[0] == pytest.approx(expected, rel=1e-14)


@pytest.mark.parametrize("chains", [
    [np.ones((4, 1))] * 2,
    [np.ones((3, 1))] * 2,
    [np.ones((4, 1)), np.ones((4, 2))],
    [np.array([[1.], [2.], [3.], [np.nan]])] * 2,
    [np.empty((4, 0, 1))] * 2,
])
def test_undefined_or_invalid_chains_fail_closed(chains):
    with pytest.raises(ValueError):
        _split_rhat(chains)
