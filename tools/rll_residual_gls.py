"""Conditional residual regression, never a likelihood correction."""
import numpy as np


def fit_gls(design, residual, covariance):
    raw = tuple(np.asarray(a) for a in (design,residual,covariance))
    if any(a.dtype.kind not in "iuf" for a in raw):
        raise ValueError('real numeric regression inputs required')
    x, y, c = (np.asarray(a, dtype=float) for a in raw)
    if x.ndim != 2 or y.ndim != 1 or x.shape[0] != y.size or c.shape != (y.size,y.size) or not x.shape[1] or y.size <= x.shape[1]:
        raise ValueError('invalid regression dimensions')
    if not all(np.all(np.isfinite(a)) for a in (x,y,c)) or not np.allclose(c,c.T,rtol=1e-12,atol=0):
        raise ValueError('nonfinite or asymmetric regression inputs')
    l = np.linalg.cholesky(c)
    a,b = np.linalg.solve(l,x),np.linalg.solve(l,y)
    u,s,vt = np.linalg.svd(a,full_matrices=False)
    cutoff = np.finfo(float).eps*max(a.shape)*s[0]
    if s[-1] <= cutoff:
        raise ValueError('rank deficient design')
    coeff = vt.T @ ((u.T@b)/s)
    cv = (vt.T / s**2) @ vt
    r = b-a@coeff
    if not all(np.all(np.isfinite(a)) for a in (coeff,cv,r)):
        raise ValueError('nonfinite fit')
    if not np.all(np.isfinite([b@b,r@r,s[0]/s[-1]])):
        raise ValueError('nonfinite diagnostic')
    return {'coefficients':coeff.tolist(),'conditional_se':np.sqrt(np.diag(cv)).tolist(),
            'chi2_before':float(b@b),'chi2_after':float(r@r),'rank':int(s.size),
            'condition':float(s[0]/s[-1]),'claim_allowed':False}
