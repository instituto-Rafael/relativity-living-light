from types import SimpleNamespace

import numpy as np
import pytest

from data.pipelines.structure_d import joint_real_likelihood_flat as flat


@pytest.mark.parametrize("success,total,accepted", [
    (False, 1.0, False),
    (True, float("inf"), False),
    (True, float("nan"), False),
    (True, 1.0, True),
])
def test_flat_optimizer_gate(monkeypatch, success, total, accepted):
    vector = np.array([70., .3, .022, .8])
    monkeypatch.setattr(flat.legacy, "differential_evolution",
                        lambda *a, **kw: SimpleNamespace(x=vector, success=success, message="test"))
    monkeypatch.setattr(flat, "evaluate_components", lambda *a: {"total": total})
    if accepted:
        actual, components = flat.fit_model(flat.MODEL_LCDM, {}, 42, 10, 1e-6)
        np.testing.assert_array_equal(actual, vector)
        assert components["total"] == total
    else:
        with pytest.raises(RuntimeError, match="optimizer did not converge"):
            flat.fit_model(flat.MODEL_LCDM, {}, 42, 10, 1e-6)
