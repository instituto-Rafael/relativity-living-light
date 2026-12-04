#!/usr/bin/env python3
"""Independent background diagnostic, not a fit or physical model promotion."""
import json
import math
import unittest


def sector(a, omega_s, zt, wt):
    """Normalized density, documented pressure, conserved-pressure alternative."""
    if not all(math.isfinite(x) for x in (a, omega_s, zt, wt)):
        raise ValueError('nonfinite input')
    if not 0 < a <= 1 or not 0 <= omega_s <= 1 or wt <= 0:
        raise ValueError('outside declared domain')
    t = (1 / a - 1 - zt) / wt
    if t >= 0:
        q = math.exp(-t)
        f, h = q / (1 + q), 1 / (1 + q)
    else:
        q = math.exp(t)
        f, h = 1 / (1 + q), q / (1 + q)
    b = a ** -3
    df = f * h / (a * wt)
    rho = omega_s * (f + h * b)
    p_doc = -omega_s * f
    drho = omega_s * (df * (1 - b) - 3 * h * b)
    residual = omega_s * df * (1 - b)
    p_cons = p_doc - residual / 3
    if not all(math.isfinite(x) for x in (rho, p_doc, drho, residual, p_cons)):
        raise ValueError('nonfinite derived value')
    return dict(rho=rho, p_doc=p_doc, drho=drho, residual=residual, p_cons=p_cons)


def audit(a, omega_s, zt, wt, z_max, tol):
    """Route known gaps; never certify identifiability or physical validity."""
    if not all(math.isfinite(x) for x in (z_max, tol)) or z_max < 0 or tol <= 0:
        raise ValueError('invalid support or tolerance')
    s = sector(a, omega_s, zt, wt)
    flags = []
    if abs(s['residual']) > tol:
        flags.append('TOKEN_VAZIO_PHYSICAL_CLOSURE')
    if omega_s == 0:
        flags.append('TOKEN_VAZIO_NULL_IDENTIFIABILITY')
    if zt > z_max:
        flags.append('TOKEN_VAZIO_TRANSITION_OUTSIDE_SUPPORT')
    return dict(sector=s, flags=flags, claim_allowed=False,
                state='SHADOW_DIAGNOSTIC_ONLY')


class TestShadow(unittest.TestCase):
    def test_null(self):
        self.assertEqual(sector(.5, 0, 1, .3)['rho'], 0)
        self.assertIn('TOKEN_VAZIO_NULL_IDENTIFIABILITY', audit(.5, 0, 1, .3, 2, 1e-9)['flags'])

    def test_present(self):
        self.assertEqual(sector(1, .02, 1, .3)['residual'], 0)

    def test_nonconservation(self):
        self.assertLess(sector(.5, .02, 1, .3)['residual'], 0)
        self.assertIn('TOKEN_VAZIO_PHYSICAL_CLOSURE', audit(.5, .02, 1, .3, 2, 1e-9)['flags'])

    def test_conserved_alternative(self):
        for a in (.1, .2, .5, .8, 1):
            s = sector(a, .02, 1, .3)
            self.assertAlmostEqual(s['drho'] + 3 * (s['rho'] + s['p_cons']), 0, places=10)

    def test_derivative_independent(self):
        for a in (.2, .5, .8):
            h = 1e-5
            d = (sector(a * math.exp(h), .02, 1, .3)['rho'] - sector(a * math.exp(-h), .02, 1, .3)['rho']) / (2*h)
            self.assertTrue(math.isclose(d, sector(a, .02, 1, .3)['drho'], rel_tol=1e-7))

    def test_support(self):
        self.assertIn('TOKEN_VAZIO_TRANSITION_OUTSIDE_SUPPORT', audit(.5, .02, 4, .3, 2, 1e-9)['flags'])
        self.assertFalse(audit(.5, .02, 1, .3, 2, 1e-9)['claim_allowed'])

    def test_extreme_logistic(self):
        for zt in (-1000, 1000):
            self.assertTrue(math.isfinite(sector(.5, .02, zt, .01)['rho']))

    def test_invalid(self):
        for a, s, z, w in ((0,.02,1,.3), (.5,.02,1,0), (.5,-.1,1,.3), (.5,.02,float('nan'),.3)):
            with self.assertRaises(ValueError):
                sector(a,s,z,w)
        with self.assertRaises(ValueError):
            audit(.5,.02,1,.3,2,0)


if __name__ == '__main__':
    print(json.dumps(audit(.5, .02, 1, .3, 2, 1e-9), sort_keys=True))
    unittest.main()
