import unittest
from rx import orbital_dynamics_v2 as o
class DynamicsTests(unittest.TestCase):
    def test_pair_momentum(self):
        a,b=o.accelerations((2,3),((0,0,0),(1,0,0)))
        self.assertAlmostEqual(2*a[0]+3*b[0],0,places=20)
    def test_reverse(self):
        m=(1e20,1e20); p=((-1e5,0,0),(1e5,0,0)); v=((0,-1,0),(0,1,0))
        q,w=o.verlet(m,p,v,10)
        r,u=o.verlet(m,q,w,-10)
        for x,y in zip(p+v,r+u):
            for a,b in zip(x,y): self.assertAlmostEqual(a,b,places=8)
    def test_gw(self):
        da,de=o.peters_rates(1e30,1e30,1e9,0)
        self.assertLess(da,0); self.assertEqual(de,0)
    def test_observables(self):
        self.assertAlmostEqual(o.transit_depth(1,10),.01)
        self.assertAlmostEqual(o.astrometric_angle(2,1,1,10),.1)
        self.assertEqual(o.gaussian_diagonal_chi2([2],[1],[.5]),4)
    def test_collision(self):
        with self.assertRaises(ValueError): o.accelerations((1,1),((0,0,0),(0,0,0)))
