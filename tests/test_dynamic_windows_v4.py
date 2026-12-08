import math, unittest
from src.rll_photonic.dynamic_windows_v4 import *
from src.rll_photonic.causal_chain_v2 import Layer,Path
from src.rll_photonic.causal_column import Slab,PC,MP
from src.rll_photonic.spectral_windows_v3 import window_response

class Dynamic(unittest.TestCase):
    def setUp(self):
        self.src=SourceWindow(0,20,1e7,1e11,(1,.4,0,0))
        self.knots=[Knot(0,5,1),Knot(20,25,1)]
    def flux(self,knots=None,a=0,b=100,nu=1e9):
        return dynamic_window(self.src,self.knots if knots is None else knots,nu,a,b)['fluence_density']
    def test_v3_identity(self):
        for g in [.5,1,2]:
            k=[Knot(0,5,1.3),Knot(20,5+20/g,1.3)]
            self.assertEqual(self.flux(k),window_response(self.src,Path(5,1.3,()),g,1e9,0,100)['fluence_density'])
    def test_before_arrival(self):self.assertEqual(self.flux(a=0,b=5),(0,0,0,0))
    def test_after_arrival(self):self.assertEqual(self.flux(a=25,b=30),(0,0,0,0))
    def test_zero_width(self):self.assertEqual(self.flux(a=10,b=10),(0,0,0,0))
    def test_bad_window(self):self.assertRaises(ValueError,self.flux,a=2,b=1)
    def test_source_coverage(self):self.assertRaisesRegex(ValueError,'SOURCE_COVERAGE',self.flux,[Knot(1,5,1),Knot(20,25,1)])
    def test_empty_history(self):self.assertRaisesRegex(ValueError,'HISTORY',self.flux,[])
    def test_emission_clock(self):self.assertRaisesRegex(ValueError,'NONMONOTONE',self.flux,[Knot(0,5,1),Knot(0,6,1),Knot(20,25,1)])
    def test_geometry_clock(self):self.assertRaisesRegex(ValueError,'NONMONOTONE',self.flux,[Knot(0,5,1),Knot(20,4,1)])
    def test_magnification(self):self.assertEqual(self.flux([Knot(0,5,1),Knot(20,25,3)])[0],40)
    def test_magnification_partial(self):self.assertEqual(self.flux([Knot(0,5,1),Knot(20,25,3)],a=5,b=15)[0],15)
    def test_dynamic_redshift(self):
        k=[Knot(0,5,1),Knot(10,25,1),Knot(20,30,1)]
        self.assertAlmostEqual(self.flux(k)[0],20*.5**3+5*2**3)
    def test_dynamic_band(self):
        s=SourceWindow(0,20,8e8,1.2e9,(1,0,0,0));k=[Knot(0,5,1),Knot(10,25,1),Knot(20,35,1)]
        self.assertEqual(dynamic_window(s,k,1e9,0,100)['fluence_density'][0],10)
    def test_split(self):
        k=[Knot(0,5,1),Knot(10,20,2),Knot(20,28,3)]
        for split in range(5,29):
            for a,b,c in zip(self.flux(k),self.flux(k,b=split),self.flux(k,a=split)):self.assertAlmostEqual(a,b+c,places=12)
    def test_partial_source(self):
        s=SourceWindow(2,18,1e8,2e9,(1,0,0,0));self.assertEqual(dynamic_window(s,self.knots,1e9,0,100)['fluence_density'][0],16)
    def test_bad_magnification(self):self.assertRaises(ValueError,self.flux,[Knot(0,5,-1),Knot(20,25,1)])
    def slab(self,ne,nu=1e8,b=0,alpha=0):return Layer(Slab(PC,ne,b,abs(b),0,0,alpha,1e4,MP*ne,0),1,nu)
    def test_variable_dispersion_conservative(self):
        k=[Knot(0,5,1,(self.slab(1e6),)),Knot(20,25,1,(self.slab(2e6),))]
        a=dynamic_window(self.src,k,1e8,0,100)
        self.assertAlmostEqual(a['fluence_density'][0],20)
        self.assertGreater(a['segments'][0]['group_clock_ratio'],1)
        self.assertEqual(self.flux(k,a=0,b=5,nu=1e8)[0],0)
    def test_absorption(self):
        k=[Knot(0,5,1,(self.slab(0),)),Knot(20,25,1,(self.slab(0,alpha=math.log(2)/PC),))]
        self.assertAlmostEqual(self.flux(k,nu=1e8)[0],15)
    def test_faraday_cone(self):
        k=[Knot(0,5,1,(self.slab(1e6,b=1e-10),)),Knot(20,25,1,(self.slab(1e6,b=-1e-10),))]
        a=self.flux(k,nu=1e8);self.assertLessEqual(math.hypot(*a[1:]),a[0]);self.assertAlmostEqual(a[2],0)
    def test_layer_band(self):self.assertRaisesRegex(ValueError,'BAND',self.flux,[Knot(0,5,1,(self.slab(1e6),)),Knot(20,25,1)])
    def test_fold(self):
        k=[Knot(0,5,1,(self.slab(1e9),)),Knot(20,25,1)]
        self.assertRaisesRegex(ValueError,'NONMONOTONE',self.flux,k,nu=1e8)
    def test_excess_clock_gradient(self):
        k=[Knot(0,5,1),Knot(20,25,1,(self.slab(1e8),))]
        self.assertRaisesRegex(ValueError,'group_clock_ratio',self.flux,k,nu=1e8)
    def test_emissivity_block(self):
        l=self.slab(0);l=Layer(l.slab,1,1e8,1)
        self.assertRaisesRegex(ValueError,'EMISSIVITY',self.flux,[Knot(0,5,1,(l,)),Knot(20,25,1)],nu=1e8)
    def test_band_cells(self):self.assertEqual(band_cells([(1,2,(1,0,0,0)),(2,4,(2,0,0,0))]),(5,0,0,0))
    def test_band_gap_overlap(self):
        for a in (1.5,2.5):self.assertRaisesRegex(ValueError,'GAP_OR_OVERLAP',band_cells,[(1,2,(1,0,0,0)),(a,4,(2,0,0,0))])
    def test_missing_band(self):self.assertRaises(ValueError,band_cells,[])
    def test_bad_stokes_band(self):self.assertRaises(ValueError,band_cells,[(1,2,(1,2,0,0))])
    def test_quadrant_missing_uncertainty(self):self.assertTrue(quadrant_interval(1,1,None,0).startswith('TOKEN_VAZIO'))
    def test_quadrant_boundary(self):self.assertEqual(quadrant_interval(1,2,1,1),'BOUNDARY_UNRESOLVED')
    def test_quadrant_resolved(self):self.assertEqual(quadrant_interval(-2,3,1,1),'RED_LATE')

class Modal(unittest.TestCase):
    def setUp(self):self.m=Mode('GW_STRAIN',1,2,3,.3)
    def test_regular(self):self.assertAlmostEqual(mode_integral_stable(self.m,.2,3),self.m.integral(.2,3),places=14)
    def test_small(self):
        for h in [1e-8,1e-12,1e-16]:self.assertAlmostEqual(mode_integral_stable(self.m,0,h)/h,math.cos(.3),delta=1e-6)
    def test_small_distant(self):
        a=1.;b=math.nextafter(a,2.);self.assertAlmostEqual(mode_integral_stable(self.m,a,b)/(b-a),self.m.value(a),places=14)
    def test_before(self):self.assertEqual(mode_integral_stable(self.m,0,1,2),0)
    def test_split(self):self.assertAlmostEqual(mode_integral_stable(self.m,0,3),mode_integral_stable(self.m,0,.1)+mode_integral_stable(self.m,.1,3),places=14)
    def test_invalid(self):self.assertRaises(ValueError,mode_integral_stable,self.m,1,0)

class Bodies(unittest.TestCase):
    def setUp(self):
        self.m=(1e20,1e20,1e19);self.r=((-1e7,0,0),(1e7,0,0),(0,2e7,0));self.v=((0,-10,0),(0,10,0),(-1,0,0))
    def test_momentum(self):
        r,v=nbody_step(self.m,self.r,self.v,100,1e4);a=nbody_invariants(self.m,self.r,self.v);b=nbody_invariants(self.m,r,v)
        for x,y in zip(a[1],b[1]):self.assertAlmostEqual(x/1e21,y/1e21,places=14)
        for x,y in zip(a[2],b[2]):self.assertAlmostEqual(x/1e28,y/1e28,places=14)
    def test_energy_convergence(self):
        e=nbody_invariants(self.m,self.r,self.v)[0]
        errors=[]
        for n in (10,20,40):
            r,v=self.r,self.v
            for _ in range(n):r,v=nbody_step(self.m,r,v,1e5/n,1e4)
            errors.append(abs(nbody_invariants(self.m,r,v)[0]/e-1))
        self.assertLess(errors[2],errors[0]/10)
    def test_reverse(self):
        r,v=nbody_step(self.m,self.r,self.v,100,1e4);r,v=nbody_step(self.m,r,v,-100,1e4)
        for a,b in zip(r+v,self.r+self.v):
            for x,y in zip(a,b):self.assertAlmostEqual(x,y,delta=1e-8)
    def test_collision(self):self.assertRaisesRegex(ValueError,'CLOSE_ENCOUNTER',nbody_step,[1,1],[(0,0,0),(1,0,0)],[(0,0,0)]*2,1,2)
    def test_crossing(self):self.assertRaisesRegex(ValueError,'DRIFT_ENCOUNTER',nbody_step,[1,1],[(-10,0,0),(10,0,0)],[(10,0,0),(-10,0,0)],2,1)
    def test_speed(self):self.assertRaisesRegex(ValueError,'SPEED',nbody_step,self.m,self.r,[(C,0,0)]*3,1,1)
    def test_compactness(self):self.assertRaisesRegex(ValueError,'COMPACTNESS',nbody_step,[1e40,1e40],self.r[:2],self.v[:2],1,1)
    def test_clock_identity(self):self.assertEqual(weak_clock_rate(0,0),1)
    def test_clock_dilation(self):self.assertAlmostEqual(weak_clock_rate(-1e-5*C*C,.001*C),1-1.05e-5)
    def test_clock_outside(self):self.assertRaises(ValueError,weak_clock_rate,-.1*C*C,0)

class Worldline(unittest.TestCase):
    def test_static(self):
        k=flat_worldline_knots([0,10],[(0,0,0)]*2,(1e10,0,0),5)
        self.assertEqual(k,(Knot(0,5,1),Knot(10,15,1)))
    def test_recession_doppler(self):
        k=flat_worldline_knots([0,10],[(0,0,0),(-.1*C*10,0,0)],(1e10,0,0))
        g=k[1].emission_s/k[1].vacuum_arrival_s
        self.assertAlmostEqual(g,math.sqrt(.9/1.1),places=14)
    def test_approach_doppler(self):
        k=flat_worldline_knots([0,10],[(0,0,0),(.1*C*10,0,0)],(1e10,0,0))
        g=k[1].emission_s/k[1].vacuum_arrival_s
        self.assertAlmostEqual(g,math.sqrt(1.1/.9),places=14)
    def test_spacelike(self):self.assertRaises(ValueError,flat_worldline_knots,[0,1],[(0,0,0),(C,0,0)],(1e10,0,0))
    def test_composition(self):
        m=(1e20,1e20);r=((-1e7,0,0),(1e7,0,0));v=((0,-10,0),(0,10,0));history=[r[0]]
        for _ in range(10):r,v=nbody_step(m,r,v,10,1e4);history.append(r[0])
        knots=flat_worldline_knots(list(range(0,101,10)),history,(1e12,0,0),1)
        src=SourceWindow(0,knots[-1].emission_s,1e8,2e9,(1,0,0,0))
        out=dynamic_window(src,knots,1e9,0,200)
        self.assertEqual(len(out['segments']),10);self.assertAlmostEqual(out['fluence_density'][0],100,delta=.001)
