"""Bounded diagnostic adaptation; never changes a likelihood or prior."""
from __future__ import annotations
import numpy as np


def _vector(x):
    if np.asarray(x).dtype.kind not in "iuf":
        raise ValueError("expected real numeric input")
    a = np.asarray(x, dtype=float)
    if a.ndim != 1 or not a.size or not np.all(np.isfinite(a)):
        raise ValueError('expected a finite nonempty vector')
    return a


def layered_energy(whitened, memberships):
    """Rows are overlapping masks on declared whitened coordinates."""
    r = _vector(whitened)
    if np.asarray(memberships).dtype.kind not in "iuf":
        raise ValueError("expected real numeric memberships")
    w = np.asarray(memberships, dtype=float)
    if w.ndim != 2 or w.shape[1] != r.size or not w.shape[0]:
        raise ValueError('membership shape mismatch')
    if not np.all(np.isfinite(w)) or np.any(w < 0):
        raise ValueError('invalid membership')
    cover = w.sum(axis=0)
    if not np.all(np.isfinite(cover)) or np.any(cover <= 0):
        raise ValueError('uncovered coordinate')
    energy = r*r
    local = (w/cover) @ energy
    chi2 = float(energy.sum())
    if not np.isfinite(chi2) or not np.isclose(local.sum(), chi2, rtol=1e-12, atol=1e-12):
        raise ValueError('energy invariant failed')
    return {'chi2': chi2, 'layer_energy': local.tolist(), 'claim_allowed': False}


def stability_snapshot(evaluate, theta, lower, upper, *, initial_step=1e-2,
                       max_levels=8, derivative_tol=1e-3, rank_rtol=1e-7,
                       rank_atol=1e-9):
    """Refine finite-difference Jacobians in a bounded dimensionless box.

    The caller supplies a frozen whitened residual function. Rank is a local
    numerical diagnostic under declared tolerances, not a confidence region.
    Adaptation changes diagnostic resolution only, never the fitted vector.
    """
    p, lo, hi = map(_vector, (theta, lower, upper))
    if p.shape != lo.shape or p.shape != hi.shape or np.any(hi <= lo):
        raise ValueError('invalid parameter box')
    if np.any(p < lo) or np.any(p > hi):
        raise ValueError('point outside box')
    if (not isinstance(max_levels, int) or isinstance(max_levels, bool) or
            not 2 <= max_levels <= 20 or not 0 < initial_step <= 0.25 or
            not 0 < derivative_tol < 1 or not 0 < rank_rtol < 1 or
            not np.isfinite(rank_atol) or rank_atol <= 0):
        raise ValueError('invalid diagnostic policy')
    span = hi-lo
    if not np.all(np.isfinite(span)):
        raise ValueError('invalid parameter scale')
    q = (p-lo)/span
    r0 = _vector(evaluate(p.copy()))
    calls = 1
    def value(qx):
        nonlocal calls
        calls += 1
        y = _vector(evaluate(np.clip(lo+span*qx, lo, hi)))
        if y.shape != r0.shape:
            raise ValueError('residual shape drift')
        return y
    trace = []
    prev = prev_s = prev_basis = None
    settled = False
    for level in range(max_levels):
        h = initial_step / (2**level)
        cols = []
        for i in range(p.size):
            a, b = q.copy(), q.copy()
            a[i], b[i] = max(0., q[i]-h), min(1., q[i]+h)
            # Symmetric in the interior; second-order one-sided at boundaries.
            if q[i] < h:
                a, b = q.copy(), q.copy()
                a[i] += h; b[i] += 2*h
                col = (-3*r0+4*value(a)-value(b))/(2*h)
            elif q[i] > 1-h:
                a, b = q.copy(), q.copy()
                a[i] -= h; b[i] -= 2*h
                col = (3*r0-4*value(a)+value(b))/(2*h)
            else:
                col = (value(b)-value(a))/(b[i]-a[i])
            cols.append(col)
        j = np.stack(cols, axis=1)
        if not np.all(np.isfinite(j)):
            raise ValueError('nonfinite Jacobian')
        _, s, vt = np.linalg.svd(j, full_matrices=j.shape[0] < j.shape[1])
        if not np.all(np.isfinite(s)):
            raise ValueError('nonfinite singular values')
        cutoff = max(rank_atol, rank_rtol*float(s[0]))
        rank = int(np.count_nonzero(s > cutoff))
        basis = vt[:rank].T @ vt[:rank]
        drift = spectrum_drift = projector_drift = None
        if prev is not None:
            drift = float(np.linalg.norm(j-prev)/max(np.linalg.norm(j), rank_atol))
            spectrum_drift = float(np.max(np.abs(s-prev_s)/np.maximum(s, cutoff)))
            projector_drift = float(np.linalg.norm(basis-prev_basis, ord=2))
            if not np.all(np.isfinite([drift, spectrum_drift, projector_drift])):
                raise ValueError('nonfinite derivative drift')
        trace.append({'step': h, 'rank': rank, 'singular_values': s.tolist(),
                      'relative_drift': drift, 'spectrum_drift': spectrum_drift,
                      'projector_drift': projector_drift})
        if (drift is not None and max(drift, spectrum_drift, projector_drift) <= derivative_tol
                and rank == trace[-2]['rank']):
            settled = True
            break
        prev, prev_s, prev_basis = j, s, basis
    calls += 1
    if not np.array_equal(_vector(evaluate(p.copy())), r0):
        raise ValueError("base residual changed during diagnostic")
    chi2 = float(r0@r0)
    if not np.isfinite(chi2):
        raise ValueError('nonfinite chi2')
    return {'chi2': chi2, 'evaluations': calls, 'trace': trace, 'settled': settled,
            'rank': rank, 'parameter_dimension': p.size, 'weak_directions': vt[rank:].tolist(),
            'least_sensitive_direction': vt[-1].tolist(),
            'condition_number': float(s[0]/s[-1]) if rank == p.size else None,
            'claim_allowed': False, 'likelihood_mutated': False}


def delta_p_diagnostic(stable, peak):
    """Descriptive conditional difference, not RMRCTI equivalence or significance."""
    s, p = np.asarray(stable), np.asarray(peak)
    if s.ndim != 1 or s.shape != p.shape or s.dtype.kind != 'b' or p.dtype.kind != 'b':
        raise ValueError('explicit boolean labels required')
    n1, n0 = int(p.sum()), int((~p).sum())
    if not n1 or not n0:
        return {'delta_p': None, 'state': 'TOKEN_VAZIO_EMPTY_GROUP', 'claim_allowed': False}
    k1, k0 = int(s[p].sum()), int(s[~p].sum())
    return {'delta_p': k1/n1-k0/n0, 'peak': [k1,n1], 'nonpeak': [k0,n0],
            'state': 'DESCRIPTIVE_ONLY', 'claim_allowed': False}
