import unittest
from rx import multiscale_fields_v3 as m
class FieldTests(unittest.TestCase):
    def test_circle(self):
        self.assertAlmostEqual(m.osculating(1,(1,0,0),(0,1,0))["eccentricity"],0)
    def test_perturbation(self):
        self.assertEqual(m.perturbation_rates(1,(1,0,0),(0,1,0),(0,0,0))["energy_rate"],0)
        self.assertEqual(m.perturbation_rates(1,(1,0,0),(0,1,0),(0,1,0))["energy_rate"],1)
    def test_disk(self):
        a=m.disk_acceleration(1,1,1,(1,0,0))
        self.assertLess(a[0],0); self.assertEqual(a[2],0)
    def test_spiral(self):
        self.assertEqual(m.spiral_planar(1,0,0,0,2,.2,0,1),(0,0))
    def test_background(self):
        self.assertEqual(m.flrw_tidal((1,0,0),2,-1),(4,0,0))
    def test_neutral(self):
        self.assertEqual(m.lorentz(0,(1,0,0),(1,2,3),(0,0,1)),(0,0,0))
    def test_plasma(self):
        self.assertAlmostEqual(m.electron_density(m.plasma_frequency(40000)),40000)
    def test_negative(self):
        with self.assertRaises(ValueError): m.plasma_frequency(-1)
