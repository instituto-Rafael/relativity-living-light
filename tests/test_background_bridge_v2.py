import unittest,math
from src.rll_photonic.background_bridge_v2 import *
B=Background('LCDM',67.4,.315,0)
class BackgroundTests(unittest.TestCase):
 def test_null_RLL(self):
  r=Background('RLL',67.4,.315,0,Os=0,zt=1,wt=.4)
  for z in (0,.5,1,2.33):self.assertAlmostEqual(H(B,z),H(r,z))
 def test_null_wCDM(self):self.assertEqual(H(B,1),H(Background('wCDM',67.4,.315,0,w0=-1),1))
 def test_null_CPL(self):self.assertEqual(H(B,1),H(Background('CPL',67.4,.315,0,w0=-1,wa=0),1))
 def test_normalization(self):self.assertAlmostEqual(H(Background('RLL',67.4,.315,0,Os=.059,zt=1.164,wt=.405),0),67.4)
 def test_eds(self):
  z=2;b=Background('LCDM',70,1,0);a=observables(b,z,147,0)
  self.assertAlmostEqual(a['DM_Mpc'],2*C_KM/70*(1-1/math.sqrt(1+z)),places=7)
  self.assertAlmostEqual(a['lookback_Gyr'],2*MPC_KM/(3*70*GYR_S)*(1-(1+z)**-1.5),places=9)
 def test_de_sitter(self):
  a=observables(Background('LCDM',70,0,0),2,147,0)
  self.assertAlmostEqual(a['DM_Mpc'],2*C_KM/70,places=10);self.assertAlmostEqual(a['lookback_Gyr'],MPC_KM/(70*GYR_S)*math.log(3),places=9)
 def test_opacity_orthogonal(self):
  a=observables(B,1,147,0);b=observables(B,1,147,.1)
  for k in ('DM_Mpc','DA_Mpc','DL_Mpc','DH_over_rd','DM_over_rd','DV_over_rd','lookback_Gyr'):self.assertEqual(a[k],b[k])
  self.assertAlmostEqual(b['mu_apparent']-a['mu_apparent'],opacity_mu(.1))
 def test_duality(self):
  a=observables(B,2,147,0);self.assertAlmostEqual(a['DL_Mpc']/a['DA_Mpc'],9)
 def test_zero_distance_typed(self):self.assertIsNone(observables(B,0,147,0)['mu_apparent'])
 def test_missing_rd(self):
  with self.assertRaisesRegex(ValueError,'TOKEN_VAZIO'):observables(B,1,None,0)
 def test_bad_budget(self):
  with self.assertRaises(ValueError):H(Background('RLL',70,.9,.01,Os=.2,zt=1,wt=.4),1)
 def test_unneeded_param(self):
  with self.assertRaises(ValueError):H(Background('LCDM',70,.3,0,w0=-1),1)
 def test_pressure_conservation(self):
  for z in (.01,.5,1,2,5):
   a=rll_sector(z,1.164,.405);self.assertLess(abs(a['continuity_conserved']),1e-11)
  self.assertGreater(abs(rll_sector(1,1.164,.405)['continuity_original']),1)
 def test_pressure_derivative(self):
  z=1;h=1e-5;f=lambda z:rll_sector(z,1.164,.405)['g'];a=rll_sector(z,1.164,.405)
  self.assertAlmostEqual(-(1+z)*(f(z+h)-f(z-h))/(2*h),a['dg_dln_a'],places=7)
