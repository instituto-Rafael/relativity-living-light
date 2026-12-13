import math,unittest
from src.rll_photonic.spectral_windows_v3 import *
from src.rll_photonic.causal_chain_v2 import Layer
from src.rll_photonic.causal_column import Slab
class V3(unittest.TestCase):
 def setUp(self):self.s=SourceWindow(0,20,1e8,1e10,(1,.2,0,0));self.p=Path(5,1,())
 def test_overlap(self):self.assertEqual(overlap(0,2,1,3),1)
 def test_overlap_disjoint(self):self.assertEqual(overlap(0,1,1,2),0)
 def test_bad_window(self):self.assertRaises(ValueError,overlap,1,0,1,2)
 def test_retarded(self):self.assertEqual(window_response(self.s,self.p,1,1e9,0,5)['fluence_density'][0],0)
 def test_duration(self):self.assertEqual(window_response(self.s,self.p,1,1e9,0,50)['fluence_density'][0],20)
 def test_redshift(self):self.assertEqual(window_response(self.s,self.p,.5,1e9,0,50)['fluence_density'][0],5)
 def test_band(self):self.assertEqual(window_response(self.s,self.p,.5,6e9,0,50)['fluence_density'][0],0)
 def test_window_split(self):
  f=lambda a,b:window_response(self.s,self.p,.5,1e9,a,b)['fluence_density'][0]
  self.assertAlmostEqual(f(0,50),f(0,17)+f(17,50))
 def test_echo(self):self.assertEqual(superpose(self.s,[self.p,Path(50,.2,())],1,1e9,50,70)[0],4)
 def test_no_paths(self):self.assertRaises(ValueError,superpose,self.s,[],1,1e9,0,10)
 def test_bad_g(self):self.assertRaises(ValueError,window_response,self.s,self.p,0,1e9,0,50)
 def test_invalid_stokes(self):self.assertRaises(ValueError,SourceWindow(0,1,1,2,(1,2,0,0)).validate)
 def test_quadrants(self):
  for x,y,k in [(1,1,'BLUE_LATE'),(1,-1,'BLUE_EARLY'),(-1,1,'RED_LATE'),(-1,-1,'RED_EARLY')]:self.assertEqual(quadrant(x,y,.1,.1),k)
 def test_missing(self):self.assertEqual(quadrant(None,0,0,0),'TOKEN_VAZIO_MISSING_OBSERVABLE')
 def test_boundary(self):self.assertEqual(quadrant(0,1,.1,.1),'BOUNDARY_UNRESOLVED')
 def test_tidal_trace(self):
  for r in [(1,0,0),(2,3,4),(-1,3,7)]:
   a=tidal(1,r);self.assertAlmostEqual(sum(a[i][i] for i in range(3)),0,places=13)
 def test_tidal_eigen(self):self.assertEqual(tidal(1,(1,0,0)),((2,0,0),(0,-1,0),(0,0,-1)))
 def test_tidal_fd(self):
  r=(2.,3.,4.);h=1e-5;a=tidal(1,r)
  for j in range(3):
   p=list(r);m=list(r);p[j]+=h;m[j]-=h
   for i,(u,v) in enumerate(zip(accel(1,p),accel(1,m))):self.assertAlmostEqual(a[i][j],(u-v)/(2*h),places=10)
 def test_tidal_scale(self):self.assertAlmostEqual(tidal(1,(2,0,0))[0][0],tidal(1,(1,0,0))[0][0]/8)
 def test_orbit_conservation(self):
  r,v=(1.,0,0),(0,1.,0);e,h=orbit_invariants(1,r,v)
  for i in range(1000):r,v=step(1,r,v,2*math.pi/1000)
  e2,h2=orbit_invariants(1,r,v);self.assertLess(abs(e2-e),1e-8);self.assertLess(abs(h2[2]-h[2]),1e-12)
 def test_orbit_reverse(self):
  r,v=(1.,0,0),(0,.8,0);r2,v2=step(1,*step(1,r,v,.01),-.01)
  for a,b in zip(r+v,r2+v2):self.assertAlmostEqual(a,b,places=14)
 def test_doppler(self):self.assertLess(orbit_shift(1e6),1);self.assertAlmostEqual(orbit_shift(-1e6)*orbit_shift(1e6),1)
 def test_doppler_limit(self):self.assertRaises(ValueError,orbit_shift,C)
 def test_collision_symmetry(self):self.assertEqual(encounter_energy(2,3,4),encounter_energy(3,2,4))
 def test_collision_bound(self):self.assertRaises(ValueError,encounter_energy,2,3,C)
 def test_mode_causal(self):self.assertEqual(Mode('GW_STRAIN',1,10,1).value(2,3),0)
 def test_mode_decay(self):self.assertAlmostEqual(Mode('GW_STRAIN',1,10,1).value(1),math.exp(-1))
 def test_mode_integral(self):
  m=Mode('SEISMIC_DISPLACEMENT',1,2,3,.1);n=20000;dt=1/n
  self.assertAlmostEqual(m.integral(0,1),sum(m.value((i+.5)*dt)*dt for i in range(n)),places=8)
 def test_mode_integral_causal(self):self.assertEqual(Mode('GW_STRAIN',1,10,1).integral(0,2,3),0)
 def test_mode_q(self):self.assertAlmostEqual(Mode('GW_STRAIN',1,10,1).quality(),10*math.pi)
 def test_no_cross_domain(self):self.assertRaises(ValueError,modal_sum,[Mode('GW_STRAIN',1,1,1)],0,'SEISMIC_DISPLACEMENT')
 def test_no_signed_optical(self):self.assertRaises(ValueError,Mode('OPTICAL_INTENSITY',1,1,1).value,0)
 def test_no_negative_tau(self):self.assertRaises(ValueError,Mode('GW_STRAIN',1,1,-1).value,0)
if __name__=='__main__':unittest.main()

class PlasmaWindows(unittest.TestCase):
 def test_chromatic_delay_and_rotation(self):
  from src.rll_photonic.causal_column import PC,MP
  s=Slab(PC,1e6,1e-10,1e-10,0,0,0,1e4,MP*1e6,4e5)
  src=SourceWindow(0,20,1e7,1e11,(1,.5,0,0))
  rows=[window_response(src,Path(0,1,(Layer(s,1,nu),)),1,nu,0,100) for nu in (1e8,1e9,1e10)]
  self.assertAlmostEqual(rows[0]['delay_s']/rows[1]['delay_s'],100,delta=.001)
  self.assertNotAlmostEqual(rows[0]['fluence_density'][1],rows[1]['fluence_density'][1])
  for row in rows:self.assertAlmostEqual(row['fluence_density'][0],20)
 def test_missing_band_binding(self):
  from src.rll_photonic.causal_column import PC,MP
  s=Slab(PC,1e6,1e-10,1e-10,0,0,0,1e4,MP*1e6,4e5)
  self.assertRaises(ValueError,window_response,SourceWindow(0,20,1e7,1e11,(1,0,0,0)),Path(0,1,(Layer(s,1,1e8),)),1,1e9,0,100)
