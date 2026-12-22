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
