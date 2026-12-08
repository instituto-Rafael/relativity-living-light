import copy
import unittest
from fractions import Fraction
from tools.math.radix_trajectory_v1 import generate, verify, scale_graph, rotate, unrotate, geometry, report


class RadixTrajectory(unittest.TestCase):
    def test_decimal_generating_formula(self):
        t = generate(1, 3, [10]*10)
        self.assertEqual(len(t['states']), 11)
        for i, s in enumerate(t['states']):
            self.assertEqual(s['A'], (10**i-1)//3)
            self.assertEqual(Fraction(s['A'], s['B'])+Fraction(s['r'], 3*s['B']), Fraction(1, 3))
        self.assertTrue(verify(t))

    def test_finite_and_periodic_distinct(self):
        for b, digit, remainder in ((3, 1, 0), (10, 3, 1), (30, 10, 0), (31, 10, 1)):
            t = generate(1, 3, [b]*10)
            self.assertEqual((t['states'][1]['d'], t['states'][1]['r']), (digit, remainder))
            self.assertEqual(len(t['states']), 11)
            self.assertTrue(verify(t))

    def test_exhaustive_signed_mixed(self):
        for q in range(1, 101):
            for p in range(-q, q+1):
                t = generate(p, q, [3, 4, 6, 9, 14, 22, 35])
                self.assertTrue(verify(t))
                for s in t['states']:
                    self.assertEqual(Fraction(s['A']*q+s['r'], q*s['B']), Fraction(p, q))

    def test_mutated_trace_rejected(self):
        t = generate(1, 3, [10]*10)
        for key in ('i', 'A', 'B', 'r', 'b', 'd'):
            m = copy.deepcopy(t)
            m['states'][4][key] += 1
            self.assertFalse(verify(m), key)
        m = copy.deepcopy(t)
        del m['states'][4]
        self.assertFalse(verify(m))
        m = copy.deepcopy(t)
        m['states'][0]['A'] = False
        self.assertFalse(verify(m))

    def test_malformed_records_fail_closed(self):
        t = generate(1, 3, [10, 10])
        for bad in (None, [], {}, 1, {'p': 1, 'q': 3, 'states': 1},
                    {'p': 1, 'q': 3, 'states': [None]},
                    {'p': 1, 'q': 3, 'states': [{}]},
                    {'p': 1, 'q': 3, 'states': tuple(t['states'])}):
            self.assertFalse(verify(bad))
        for key in ('i', 'B', 'A', 'r', 'b', 'd'):
            bad = copy.deepcopy(t)
            del bad['states'][1][key]
            self.assertFalse(verify(bad), key)
        self.assertTrue(verify(t))
        self.assertTrue(verify(generate(-1, 3, [])))

    def test_graph_same_sum_different_path(self):
        a = scale_graph([(1, 3)]*10)
        b = scale_graph([(10, 3)])
        self.assertEqual(Fraction(a['prefixes'][-1], a['scale']), Fraction(10, 3))
        self.assertEqual(Fraction(b['prefixes'][-1], b['scale']), Fraction(10, 3))
        self.assertNotEqual(a['prefixes'], b['prefixes'])
        self.assertEqual(len(a['prefixes']), 11)
        self.assertEqual(scale_graph([(1, 3), (1, 6), (1, 5)])['scale'], 30)

    def test_triangular_metric_and_inverse(self):
        for u in range(-20, 21):
            for v in range(-20, 21):
                a, b = rotate(u, v)
                self.assertEqual(a*a+a*b+b*b, u*u+u*v+v*v)
                self.assertEqual(unrotate(a, b), (u, v))
        for row in geometry(generate(1, 3, [10]*10)):
            self.assertEqual(6*row['turns']+row['phase'], 3*row['i'])
            self.assertEqual(row['radius_denominator'], 10**row['i'])

    def test_domain_and_claim_boundary(self):
        for p, q, bases in ((1, 0, [10]), (1, 3, [1]), (True, 3, [10]), (1, 3, [True]), (1, 3, [10]*129)):
            with self.assertRaises(ValueError):
                generate(p, q, bases)
        self.assertIs(report()['claim_allowed'], False)
        self.assertEqual(report()['physical_model'], 'NOT_TESTED')


if __name__ == '__main__':
    unittest.main()
