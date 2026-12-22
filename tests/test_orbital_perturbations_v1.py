import math
import unittest
from rx import orbital_perturbations_v1 as o
class OrbitalReferenceTests(unittest.TestCase):
    def test_ellipse(self):
        self.assertAlmostEqual(o.axis_ratio(.5),math.sqrt(3)/2)
        self.assertAlmostEqual(o.ellipse(2,.5,0),1)
        self.assertAlmostEqual(o.ellipse(2,.5,math.pi),3)
    def test_tidal(self):
        t=o.tidal(1,(1,0,0))
        self.assertEqual(t,((2,0,0),(0,-1,0),(0,0,-1)))
    def test_third_origin(self):
        self.assertEqual(o.third_body(1,(0,0,0),(2,0,0)),(0,0,0))
    def test_composition(self):
        a,p=o.compose(1,(1,0,0),(0,1,0))
        self.assertEqual(a,(-1,0,0))
        self.assertEqual(set(p),{"newton"})
    def test_mass_roundtrip(self):
        m=5.9722e24
        k=o.rv_amplitude(31557600,1.98847e30,m,.1,math.pi/2)
        self.assertAlmostEqual(o.mass_from_rv(k,31557600,1.98847e30,.1,math.pi/2)/m,1)
    def test_degeneracy(self):
        with self.assertRaises(ValueError): o.mass_from_rv(1,1,1,0,0)
    def test_singular(self):
        with self.assertRaises(ValueError): o.gravity(1,(0,0,0))
        with self.assertRaises(ValueError): o.axis_ratio(1)
    def test_spectrum(self):
        self.assertEqual(o.spectral_shift(0,-100,0),100/o.C**2)
    def test_classify(self):
        self.assertEqual(o.classify(1,(1,0,0),(0,1,0))["orbit"],"BOUND")
