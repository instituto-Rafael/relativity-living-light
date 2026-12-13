import math, unittest, random
from dataclasses import replace
from src.rll_photonic.causal_column import point_lens, propagate, vacuum_spectral_shift, AU
from src.rll_photonic.causal_chain_v2 import *
S=Slab(PC,1e6,1e-10,1e-10,0,0,0,1e4,MP*1e6,4e5)
M=1.98847e36
N=1e9

def L(s=S,g=1,nu=N,j=0): return Layer(s,g,nu/g,j)

class Transfer(unittest.TestCase):
 def test_identity(self): self.assertEqual(transfer((1,.3,.4,0),[],N)['stokes'],(1,.3,.4,0))
 def test_v1_equivalence(self):
  a=transfer((1,.3,.4,0),[L()],N);b=propagate((1,.3,.4,0),[S],N)
  self.assertEqual(a['stokes'],b['stokes']);self.assertEqual(a['excess_delay_observer_s'],b['dispersion_s'])
 def test_redshift_dm(self): self.assertAlmostEqual(transfer((1,0,0,0),[L(g=.5)],N)['dm_effective_pc_cm3'],.5)
 def test_redshift_rm(self): self.assertAlmostEqual(transfer((1,0,0,0),[L(g=.5)],N)['rm_effective_rad_m2'],.812/4)
 def test_redshift_delay(self): self.assertAlmostEqual(transfer((1,0,0,0),[L(g=.5)],N)['excess_delay_observer_s']/transfer((1,0,0,0),[L()],N)['excess_delay_observer_s'],.5,places=7)
 def test_emission_vacuum(self):
  a=transfer((0,0,0,0),[L(replace(S,length_m=2),g=.5,j=4)],N);self.assertEqual(a['stokes'][0],1)
 def test_emission_thick(self):
  s=replace(S,length_m=2,alpha_other_m_inv=1000);a=transfer((1,0,0,0),[L(s,j=4)],N);self.assertAlmostEqual(a['stokes'][0],.004)
 def test_emission_split(self):
  s=replace(S,length_m=2,alpha_other_m_inv=.5);a=transfer((1,.3,.4,0),[L(s,j=4)],N);b=transfer((1,.3,.4,0),[L(replace(s,length_m=1),j=4)]*2,N)
  for x,y in zip(a['stokes'],b['stokes']):self.assertAlmostEqual(x,y,places=13)
 def test_emission_order(self):
  s=replace(S,length_m=1,alpha_other_m_inv=1);a=L(s,j=1);b=L(s,j=0)
  self.assertLess(transfer((0,0,0,0),[a,b],N)['stokes'][0],transfer((0,0,0,0),[b,a],N)['stokes'][0])
 def test_reverse_b(self):self.assertAlmostEqual(transfer((1,0,0,0),[L(),L(replace(S,b_parallel_t=-1e-10))],N)['faraday_rad'],0)
 def test_missing(self):
  with self.assertRaisesRegex(ValueError,'TOKEN_VAZIO'):transfer((1,0,0,0),[L(replace(S,ne_m3=None))],N)
 def test_boolean(self):
  with self.assertRaises(ValueError):transfer((1,0,0,0),[L(replace(S,ne_m3=True))],N)
 def test_band(self):
  with self.assertRaisesRegex(ValueError,'BAND'):transfer((1,0,0,0),[Layer(S,.5,N)],N)
 def test_bad_polarization(self):
  with self.assertRaises(ValueError):transfer((1,1.1,0,0),[],N)
 def test_infinite_input(self):
  with self.assertRaises(ValueError):transfer((1,0,0,0),[L(replace(S,alpha_other_m_inv=float('inf')))],N)
 def test_overflow(self):
  with self.assertRaises((ValueError,OverflowError)):transfer((1,0,0,0),[L(replace(S,alpha_other_m_inv=1e308))],N)
 def test_random_split(self):
  rng=random.Random(724)
  for i in range(150):
   s=replace(S,length_m=rng.uniform(1e10,PC),alpha_other_m_inv=rng.uniform(0,1e-17));g=rng.uniform(.2,1.5);j=1e-18
   a=transfer((1,.3,.4,0),[L(s,g,j=j)],N);b=transfer((1,.3,.4,0),[L(replace(s,length_m=s.length_m/3),g,j=j)]*3,N)
   for x,y in zip(a['stokes'],b['stokes']):self.assertTrue(math.isclose(x,y,abs_tol=3e-14,rel_tol=3e-14))
   self.assertLessEqual(math.hypot(*a['stokes'][1:]),a['stokes'][0]+1e-14)

class Lens(unittest.TestCase):
 def test_vacuum_limit(self):
  for y in (.001,.1,1,10,100):
   a=lens_images(M,y,.5);b=point_lens(M,y,.5)
   for aa,bb in zip(a,b):
    self.assertTrue(math.isclose(aa['mu'],bb[1],rel_tol=1e-7,abs_tol=1e-15));self.assertAlmostEqual(aa['delay_s'],bb[0],delta=1e-8*max(1,bb[0]))
 def test_group_delay_positive(self):
  t0=4*G*M/C**3
  for a in lens_images(M,1,0,1,1):
   x=a['x'];vac=t0*(.5*(x-1)**2-math.log(abs(x)))
   self.assertAlmostEqual(a['raw_arrival_s']-vac,math.exp(-.5*x*x),places=12)
 def test_stationarity(self):
  for a in lens_images(M,1,0,1,1):self.assertLess(abs(a['residual']),1e-12)
 def test_chromatic(self):self.assertNotEqual(lens_images(M,1,0,1)[0]['x'],lens_images(M,1,0,.01)[0]['x'])
 def test_parity(self):self.assertEqual([x['parity'] for x in lens_images(M,1,0,1)],[1,-1])
 def test_alignment_reject(self):
  with self.assertRaises(ValueError):lens_images(M,0,0)
 def test_caustics_reject(self):
  with self.assertRaises(ValueError):lens_images(M,1,0,100)
 def test_echo(self):self.assertEqual(unresolved_pulse(12,4,1,N,[Path(0,1,()),Path(10,.2,())])['relative_flux'],.2)
 def test_blueshift_duration(self):self.assertEqual(pulse_relative(6,0,10,2),0)
 def test_background_reject(self):
  with self.assertRaises(ValueError):unresolved_pulse(0,4,1,N,[Path(0,1,(L(j=1),))])
 def test_no_paths(self):
  with self.assertRaisesRegex(ValueError,'TOKEN_VAZIO'):unresolved_pulse(0,1,1,N,[])
 def test_screen_once(self):
  a=lensed_screen_pulse(1,20,1,N,M,1,0,L(),1)
  for x in a['images']:
   self.assertAlmostEqual(x['delay_s'],x['image']['raw_arrival_s']-min(r['raw_arrival_s'] for r in lens_images(M,1,0)))
   self.assertLess(abs(x['screen_exact_delay_s']-x['screen_leading_delay_s']),1e-11)
 def test_screen_null(self):
  r=lensed_screen_pulse(1,20,1,N,M,1,0,L(replace(S,ne_m3=0)),1)
  self.assertAlmostEqual(r['relative_flux'],point_lens(M,1)[0][1])
 def test_screen_foreground(self):
  a=lensed_screen_pulse(1,20,1,N,M,1,0,L(),1);b=lensed_screen_pulse(1,20,1,N,M,1,0,L(),1,[L()])
  for x,y in zip(a['images'],b['images']):self.assertAlmostEqual(y['delay_s']-x['delay_s'],slab_observables(S,N)['dispersion_s'],places=10)
 def test_screen_frame_reject(self):
  with self.assertRaises(ValueError):lensed_screen_pulse(1,20,1,N,M,1,1,L(),1)

class Ray(unittest.TestCase):
 def test_flat_null(self):self.assertLess(abs(spherical_ray(0,1e10,0,N)['deflection_rad']),1e-11)
 def test_weak_gravity(self):
  r=spherical_ray(1e30,1e10,0,N);self.assertTrue(math.isclose(r['deflection_rad'],4*G*1e30/(C*C*r['impact_m']),rel_tol=2e-6))
 def test_flat_plasma_exact(self):
  for f in (1e7,1e8,3e8):
   a=spherical_ray(0,1e10,f,N);self.assertAlmostEqual(a['deflection_rad'],math.pi*(math.sqrt(1-(f/N)**2)-1),places=11)
 def test_convergence(self):
  a=spherical_ray(1e30,3000,1e8,N,steps=1024);b=spherical_ray(1e30,3000,1e8,N,steps=2048)
  self.assertLess(abs(a['deflection_rad']-b['deflection_rad']),1e-10)
 def test_photon_sphere_reject(self):
  with self.assertRaises(ValueError):spherical_ray(1e30,2.5*G*1e30/C**2,0,N)
 def test_plasma_cutoff_reject(self):
  with self.assertRaises(ValueError):spherical_ray(0,1e10,9e8,N)
 def test_steps_reject(self):
  with self.assertRaises(ValueError):spherical_ray(0,1e10,0,N,steps=33)

class MHD(unittest.TestCase):
 def test_parker_mass_flux(self):
  a=parker_wind(1e6,1e-9,1e5,AU,2*AU,4e5,2e-6);self.assertAlmostEqual(a['ne_m3'],2.5e5)
 def test_parker_radial(self):self.assertEqual(parker_wind(1e6,1e-9,1e5,AU,2*AU,4e5,0)['bphi_t'],0)
 def test_parker_temperature(self):self.assertAlmostEqual(parker_wind(1e6,1e-9,1e5,AU,2*AU,4e5,0,1.5)['temperature_k'],5e4)
 def test_compression_normal(self):self.assertEqual(compression_vector((1,2,3),(1,0,0),(1,0,0),4)['B_los_t'],1)
 def test_compression_transverse(self):self.assertEqual(compression_vector((1,2,3),(1,0,0),(0,1,0),4)['B_los_t'],8)
 def test_compression_inverse(self):
  a=compression_vector((1,2,3),(1,0,0),(0,1,0),4);b=compression_vector(a['B_t'],(1,0,0),(0,1,0),.25);self.assertEqual(b['B_t'],(1,2,3))
 def test_compression_bad_normal(self):
  with self.assertRaises(ValueError):compression_vector((1,2,3),(2,0,0),(1,0,0),4)
 def test_hydro_limit(self):
  r,u,p,g=1e-20,4e5,1e-12,5/3; m2=r*u*u/(g*p)
  self.assertAlmostEqual(perpendicular_shock(r,u,p,0,g)['compression'],(g+1)*m2/((g-1)*m2+2))
 def test_magnetic_limits(self):self.assertLess(perpendicular_shock(1e-20,4e5,1e-12,1e-8)['compression'],perpendicular_shock(1e-20,4e5,1e-12,0)['compression'])
 def test_reject_subfast(self):
  with self.assertRaises(ValueError):perpendicular_shock(1e-20,4e5,1e-12,1e-7)
 def test_shock_random(self):
  rng=random.Random(889);count=0
  for _ in range(200):
   r=10**rng.uniform(-23,-18);u=rng.uniform(2e4,8e5);p=r*u*u*rng.uniform(.001,.2);B=math.sqrt(MU0*r*u*u*rng.uniform(0,.3));a=perpendicular_shock(r,u,p,B)
   self.assertLess(max(map(abs,a['residuals'].values())),1e-10);self.assertGreater(a['compression'],1);self.assertLess(a['compression'],4);count+=1
  self.assertEqual(count,200)
 def test_cx_survival(self):self.assertAlmostEqual(charge_exchange_survival(1e6,1e-19,1e13),math.exp(-1))

class Inference(unittest.TestCase):
 def test_chi2_diag(self):self.assertAlmostEqual(cholesky_chi2([1,2],[[1,0],[0,4]]),2)
 def test_chi2_correlated(self):self.assertAlmostEqual(cholesky_chi2([1,2],[[2,1],[1,3]]),1.4)
 def test_covariance_asymmetric(self):
  with self.assertRaises(ValueError):cholesky_chi2([1,2],[[2,1],[0,3]])
 def test_covariance_indefinite(self):
  with self.assertRaises(ValueError):cholesky_chi2([1,2],[[1,2],[2,1]])
 def test_covariance_singular(self):
  with self.assertRaises(ValueError):cholesky_chi2([1,2],[[1,1],[1,1]])
 def test_covariance_missing(self):
  with self.assertRaisesRegex(ValueError,'TOKEN_VAZIO'):cholesky_chi2([1,2],[[1,None],[None,1]])
 def test_opacity(self):self.assertAlmostEqual(opacity_mu(.1),.10857362047581295)
 def test_detector(self):self.assertEqual(detector_response([1,2],[[.5,1],[1,0]]),[2.5,1])
 def test_detector_negative(self):
  with self.assertRaises(ValueError):detector_response([1,2],[[1,-1]])
 def test_bounds_signed(self):
  r=dispersion_faraday_bounds(PC,(1e6,2e6),(-1e-10,2e-10),.5,N)['bounds'];self.assertAlmostEqual(r['rm_effective_rad_m2'][0],-.406);self.assertAlmostEqual(r['rm_effective_rad_m2'][1],.812)
 def test_bounds_random(self):
  r=dispersion_faraday_bounds(PC,(1e6,2e6),(-1e-10,2e-10),.5,N)['bounds'];rng=random.Random(123)
  for _ in range(200):
   b=rng.uniform(-1e-10,2e-10);x=transfer((1,0,0,0),[L(replace(S,ne_m3=rng.uniform(1e6,2e6),b_parallel_t=b,b_total_t=abs(b)),g=.5)],N)
   for k,v in r.items():self.assertLessEqual(v[0],x[k]);self.assertLessEqual(x[k],v[1])
 def test_claim_never(self):self.assertFalse(transfer((1,0,0,0),[],N)['claim_allowed'])

if __name__=='__main__':unittest.main()
