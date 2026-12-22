import unittest
from rx.instrument_routes_v1 import predict
class InstrumentRoutesTests(unittest.TestCase):
    def test_transit(self):
        self.assertAlmostEqual(predict("TRANSIT",{"rp":1,"rs":10},{"weak_field":True})["value"],.01)
    def test_wrong_regime(self):
        with self.assertRaises(ValueError): predict("PLASMA",{"ne":1},{"weak_field":True})
    def test_missing(self):
        with self.assertRaises(ValueError): predict("TRANSIT",{"rp":1},{"weak_field":True})
    def test_unknown(self):
        with self.assertRaises(ValueError): predict("UNKNOWN",{}, {})
    def test_all_routes(self):
        cases=[
            ("RV",dict(K=2,e=0,nu=0,omega=0),dict(weak_field=True),2),
            ("TRANSIT",dict(rp=1,rs=10),dict(weak_field=True),.01),
            ("ASTROMETRY",dict(a=10,star=9,planet=1,distance=100),dict(weak_field=True),.01),
            ("PLASMA",dict(ne=1),dict(plasma=True),8.9786628),
            ("LENS",dict(mass=1e30,dl=1e20,ds=2e20,dls=1e20),dict(observational_projection=True),3.8538e-9),
            ("SPECTRUM",dict(v_rad=299792.458,phi_emit=0,phi_obs=0),dict(post_newtonian=True),.001)]
        for route,params,region,expected in cases:
            with self.subTest(route=route):
                self.assertAlmostEqual(predict(route,params,region)["value"]/expected,1,places=4)
    def test_nonfinite(self):
        with self.assertRaises(ValueError): predict("TRANSIT",{"rp":float("nan"),"rs":10},{"weak_field":True})
    def test_conflicting_regime(self):
        with self.assertRaises(ValueError): predict("TRANSIT",{"rp":1,"rs":10},{"weak_field":True,"strong_gravity":True})
