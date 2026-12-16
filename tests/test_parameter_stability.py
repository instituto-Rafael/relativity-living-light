import numpy as np
import pytest
from tools.parameter_stability import layered_energy, stability_snapshot, delta_p_diagnostic


def test_overlays():
    r = [1.,-2.,3.]
    assert layered_energy(r, [[1,1,0],[0,1,1],[1,0,1]])['chi2'] == 14
    assert sum(layered_energy(r, [[1,1,0],[0,1,1]])['layer_energy']) == pytest.approx(14)

@pytest.mark.parametrize('w', [[[1,0,0]],[[1,-1,1]],[[1,1,float('nan')]],[[1,1]]])
def test_reject_masks(w):
    with pytest.raises(ValueError): layered_energy([1,2,3],w)


def test_rank_null():
    d = stability_snapshot(lambda p: [p[0],p[1]*p[2]], [0.5,0,0.5], [0,0,0], [1,1,1])
    assert d['settled'] and d['rank'] == 2 and d['condition_number'] is None
    assert d['weak_directions'][0][2] == pytest.approx(1,abs=1e-12) or d['weak_directions'][0][2] == pytest.approx(-1,abs=1e-12)


def test_rank_full():
    d = stability_snapshot(lambda p: [p[0],p[1]], [0.3,0.8], [0,0], [1,1])
    assert d['settled'] and d['rank'] == 2
    assert d['condition_number'] == pytest.approx(1)


def test_refinement_and_limit():
    f=lambda p: [np.sin(40*p[0]),p[1]]
    d=stability_snapshot(f,[0.51,0.5],[0,0],[1,1],max_levels=8)
    assert d['settled'] and len(d['trace'])>2
    assert d['evaluations'] <= 2+2*2*8
    assert not stability_snapshot(f,[0.51,0.5],[0,0],[1,1],max_levels=2,derivative_tol=1e-12)['settled']


def test_boundary():
    d=stability_snapshot(lambda p: [p[0]**2,p[1]], [1,0],[0,0],[1,1])
    assert d['settled'] and d['rank']==2
    assert d['trace'][-1]['singular_values'] == pytest.approx([2,1])

@pytest.mark.parametrize('point,lo,hi', [([2],[0],[1]),([0],[1],[1]),([float('nan')],[0],[1])])
def test_invalid_box(point,lo,hi):
    with pytest.raises(ValueError): stability_snapshot(lambda p:p,point,lo,hi)


def test_nonfinite_and_drift():
    with pytest.raises(ValueError): stability_snapshot(lambda p:[float('inf')],[0.5],[0],[1])
    with pytest.raises(ValueError): stability_snapshot(lambda p:[0] if p[0]==0.5 else [0,1],[0.5],[0],[1])


def test_delta():
    d=delta_p_diagnostic([True,True,False,False],[True,False,True,False])
    assert d['delta_p']==0
    assert delta_p_diagnostic([True],[True])['delta_p'] is None
    with pytest.raises(ValueError): delta_p_diagnostic([1,0],[True,False])


def test_weak_spectrum_not_hidden_by_strong_axis():
    f=lambda p: [1e4*p[0], np.sin(40*p[1])]
    d=stability_snapshot(f,[0.5,0.51],[0,0],[1,1],max_levels=8)
    assert d['settled'] and len(d['trace'])>2
    assert d['trace'][1]['relative_drift']<1e-3
    assert d['trace'][1]['spectrum_drift']>1e-3


def test_mutable_baseline():
    count=[0]
    def f(p):
        count[0]+=1
        return [p[0]+count[0]]
    with pytest.raises(ValueError, match='base residual changed'):
        stability_snapshot(f,[0.5],[0],[1])


def test_complex_rejected():
    with pytest.raises(ValueError): layered_energy(np.array([1+2j]),[[1]])
    with pytest.raises(ValueError): layered_energy([1],np.array([[1+2j]]))
