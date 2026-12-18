import numpy as np
import pytest
from tools.rll_residual_gls import fit_gls
from rx.parameter_stability import layered_energy, delta_p_diagnostic


def test_exact_and_permutation():
    x=np.column_stack([np.ones(5),np.arange(5)])
    c=np.eye(5)+.1; y=x@np.array([2.,-3.]); p=[4,2,0,3,1]
    a=fit_gls(x,y,c); b=fit_gls(x[p],y[p],c[np.ix_(p,p)])
    assert a['coefficients']==pytest.approx([2,-3])
    assert b['coefficients']==pytest.approx(a['coefficients'])
    assert a['chi2_after']<1e-25

@pytest.mark.parametrize('x,y,c',[(np.ones((3,2)),[1,2,3],np.eye(3)),(np.ones((3,1)),[1,2,3],np.diag([1,1,-1])),(np.ones((3,1)),[1,2,3],[[1,.2,0],[0,1,0],[0,0,1]]),(np.ones((3,1)),[1,np.nan,3],np.eye(3))])
def test_invalid(x,y,c):
    with pytest.raises((ValueError,np.linalg.LinAlgError)): fit_gls(x,y,c)


def test_core():
    assert layered_energy([1,2],[[1,1],[1,0]])['chi2']==5
    assert delta_p_diagnostic([True,False],[True,False])['delta_p']==1
    with pytest.raises(ValueError): layered_energy([1,2],[[1,0]])


def test_complex_and_text_rejected():
    for y in ([1+2j,2,3],['1','2','3']):
        with pytest.raises(ValueError,match='real numeric'):
            fit_gls(np.ones((3,1)),y,np.eye(3))
