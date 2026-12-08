import math
import unittest
from dataclasses import replace
from src.rll_photonic.causal_column import *

S=Slab(PC,1e6,1e-10,1e-10,0,0,0,1e4,MP*1e6,4e5)
class TestPCL(unittest.TestCase):
    def test_vacuum(self):
        s=Slab(1e9,0,0,0,0,0,0,0,0,0)
        r=propagate((1,.3,.4,0),[s],1e9)
        self.assertEqual(r['stokes'],(1,.3,.4,0)); self.assertEqual(r['dispersion_s'],0)
    def test_dm(self): self.assertAlmostEqual(slab_observables(S,1e9)['dm_pc_cm3'],1)
    def test_rm(self): self.assertAlmostEqual(slab_observables(S,1e9)['rm_rad_m2'],.812)
    def test_delay(self): self.assertAlmostEqual(slab_observables(S,1e9)['dispersion_s'],.0041488,places=6)
    def test_frequency(self):
        a=slab_observables(S,1e9); b=slab_observables(S,2e9)
        self.assertAlmostEqual(a['dispersion_s']/b['dispersion_s'],4,places=7)
        self.assertAlmostEqual(a['faraday_rad']/b['faraday_rad'],4)
    def test_reverse_b(self):
        self.assertAlmostEqual(slab_observables(replace(S,b_parallel_t=-1e-10),1e9)['rm_rad_m2'],-.812)
    def test_polarization(self):
        r=propagate((1,.3,.4,0),[S],1e9); self.assertAlmostEqual(math.hypot(*r['stokes'][1:]),.5)
    def test_absorption(self):
        s=replace(S,neutral_h_m3=1e5,sigma_h_m2=1e-22)
        r=propagate((1,.3,.4,0),[s],1e9); self.assertAlmostEqual(r['tau'],.308567758149)
        self.assertAlmostEqual(r['removed_I']+r['stokes'][0],1)
    def test_segment_split(self):
        a=propagate((1,.3,.4,0),[S],1e9); b=propagate((1,.3,.4,0),[replace(S,length_m=PC/2)]*2,1e9)
        self.assertEqual(a,b)
    def test_missing(self):
        with self.assertRaises(ValueError): slab_observables(replace(S,ne_m3=None),1e9)
    def test_nan(self):
        with self.assertRaises(ValueError): slab_observables(replace(S,ne_m3=float('nan')),1e9)
    def test_negative(self):
        with self.assertRaises(ValueError): slab_observables(replace(S,ne_m3=-1),1e9)
    def test_cutoff(self):
        with self.assertRaises(ValueError): slab_observables(S,plasma_frequency_hz(S.ne_m3))
    def test_magnetic_domain(self):
        with self.assertRaises(ValueError): slab_observables(replace(S,b_total_t=1),1e9)
    def test_relativistic_domain(self):
        with self.assertRaises(ValueError): slab_observables(replace(S,temperature_e_k=1e10),1e9)
    def test_stokes_invalid(self):
        with self.assertRaises(ValueError): propagate((1,2,0,0),[],1e9)
    def test_b_projection(self):
        with self.assertRaises(ValueError): slab_observables(replace(S,b_parallel_t=2e-10),1e9)
    def test_lens(self):
        p=point_lens(1.98847e30,1); self.assertGreater(p[1][0],0); self.assertAlmostEqual(sum(w for _,w in p),3/math.sqrt(5))
    def test_lens_domain(self):
        with self.assertRaises(ValueError): point_lens(1e30,0)
    def test_source_ended(self): self.assertEqual(received_top_hat(105,0,20,100,0,[(0,1)]),1)
    def test_echo(self): self.assertEqual(received_top_hat(125,0,20,100,0,[(0,1),(10,.2)]),.2)
    def test_dilation(self): self.assertEqual(received_top_hat(130,0,20,100,1,[(0,1)]),1)
    def test_wind(self): self.assertEqual(wind_density(1e6,AU,2*AU),250000)
    def test_potential(self):
        self.assertLess(ambipolar_delta_v(1e6,1e5,4e4),0)
        self.assertAlmostEqual(ambipolar_delta_v(1e6,1e5,4e4),-ambipolar_delta_v(1e5,1e6,4e4))
    def test_exchange(self): self.assertAlmostEqual(charge_exchange_rate_s(1e5,1e-19,4e5),4e-9)
    def test_pressure(self): self.assertAlmostEqual(slab_observables(S,1e9)['magnetic_mass_equiv_kg_m3']*C*C,S.b_total_t**2/(2*MU0))
    def test_column(self): self.assertEqual(photon_column(1e6,1e3),1e9)
    def test_claim(self): self.assertFalse(propagate((1,0,0,0),[S],1e9)['claim_allowed'])
    def test_compression(self):
        a=slab_observables(S,1e9); b=slab_observables(compressed_perpendicular(S,2),1e9)
        self.assertAlmostEqual(b['dm_pc_cm3'],a['dm_pc_cm3'])
        self.assertAlmostEqual(b['rm_rad_m2'],2*a['rm_rad_m2'])
        self.assertAlmostEqual(b['magnetic_pressure_pa']/a['magnetic_pressure_pa'],4)
    def test_static_redshift(self):
        m=1e30; rs=2*G*m/C**2
        self.assertAlmostEqual(schwarzschild_static_redshift(m,2*rs,4*rs),math.sqrt(2/3))
    def test_horizon_reject(self):
        m=1e30
        with self.assertRaises(ValueError): schwarzschild_static_redshift(m,G*m/C**2,1e10)
    def test_intensity_invariant(self):
        nu,st=vacuum_spectral_shift(1e9,(1,.3,.4,0),.5)
        self.assertEqual(nu,5e8); self.assertAlmostEqual(st[0],.125)
        self.assertAlmostEqual(st[0]/nu**3,1/(1e9)**3,delta=1e-40)
if __name__=='__main__': unittest.main()
