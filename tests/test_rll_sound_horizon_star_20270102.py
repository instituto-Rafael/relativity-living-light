import numpy as np
import pytest
from data.pipelines.structure_d import joint_real_likelihood as j

def test_radiation_only_sound_horizon_analytic():
    h0, ob, z = 70.0, 0.0224, 1089.92
    radiation = 9e-5
    def e2(redshift, *params):
        return radiation * (1 + redshift)**4
    b = 3 * ob / (4 * 2.469e-5)
    a = 1 / (1 + z)
    expected = j.C_KMS / (np.sqrt(3 * radiation) * h0) * 2 * a / (np.sqrt(1 + b*a) + 1)
    assert j.sound_horizon_star_mpc(e2, (h0,), ob, z) == pytest.approx(expected, rel=1e-7)

def test_invalid_early_expansion_rejected():
    with pytest.raises(ValueError):
        j.sound_horizon_star_mpc(lambda z, *p: -1, (70,), 0.0224, 1089.92)

def test_invalid_baryon_density_rejected():
    with pytest.raises(ValueError):
        j.sound_horizon_star_mpc(lambda z, *p: 1, (70,), 0, 1089.92)
