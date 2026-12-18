"""Standard-library diagnostics; no likelihood, prior or runtime mutation."""
from __future__ import annotations
import math
from numbers import Real


def _real_vector(values):
    a = list(values)
    if not a or any(isinstance(x, bool) or not isinstance(x, Real) for x in a):
        raise ValueError('expected real numeric vector')
    a = [float(x) for x in a]
    if not all(math.isfinite(x) for x in a):
        raise ValueError('nonfinite vector')
    return a


def layered_energy(whitened, memberships):
    """Partition whitened residual energy, without double counting."""
    r = _real_vector(whitened)
    w = [_real_vector(row) for row in memberships]
    if not w or any(len(row) != len(r) or any(x < 0 for x in row) for row in w):
        raise ValueError('invalid membership')
    try:
        cover = [math.fsum(col) for col in zip(*w)]
        if any(not math.isfinite(x) or x <= 0 for x in cover):
            raise ValueError('uncovered coordinate')
        energy = [x*x for x in r]
        chi2 = math.fsum(energy)
        local = [math.fsum((x/c)*e for x,c,e in zip(row,cover,energy)) for row in w]
        if not math.isfinite(chi2) or not math.isclose(math.fsum(local),chi2,rel_tol=1e-12,abs_tol=1e-12):
            raise ValueError('energy invariant failed')
    except OverflowError as exc:
        raise ValueError('energy overflow') from exc
    return {'chi2':chi2,'layer_energy':local,'claim_allowed':False}


def delta_p_diagnostic(stable, peak):
    """Descriptive conditional proportions; not significance or equivalence."""
    s,p = list(stable),list(peak)
    if len(s)!=len(p) or any(type(x) is not bool for x in s+p):
        raise ValueError('explicit boolean labels required')
    n1,n0=sum(p),len(p)-sum(p)
    if not n1 or not n0:
        return {'delta_p':None,'state':'TOKEN_VAZIO_EMPTY_GROUP','claim_allowed':False}
    k1=sum(a and b for a,b in zip(s,p))
    k0=sum(a and not b for a,b in zip(s,p))
    return {'delta_p':k1/n1-k0/n0,'peak':[k1,n1],'nonpeak':[k0,n0],
            'state':'DESCRIPTIVE_ONLY','claim_allowed':False}
