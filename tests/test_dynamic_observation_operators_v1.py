import math
import pytest
from rx.dynamic_observation_operators_v1 import state, observe

def test_normalization():
    assert state(0,70,.3,.1,1,.2)[0] == pytest.approx(70)

def test_conservation():
    p=(70,.3,.1,1,.2)
    z=1.2
    d=1e-5
    _,rho,pressure=state(z,*p)
    derivative=-(1+z)*(state(z+d,*p)[1]-state(z-d,*p)[1])/(2*d)
    assert derivative == pytest.approx(-3*(rho+pressure),rel=1e-7)

def test_nested():
    assert state(2,70,.3,0,1,.2)==state(2,70,.3,0,4,.5)

def test_quadrature():
    p=(70,.3,.1,1,.2)
    assert observe(2,p,147,256)["DL"]==pytest.approx(observe(2,p,147,512)["DL"],rel=1e-7)

def test_negative():
    with pytest.raises(ValueError):
        state(0,70,.9,.2,1,.2)
