import unittest
from rx import event_history_v5 as m
class HistoryTests(unittest.TestCase):
    def test_replay(self):
        a=m.Source("a",1,(0,0,0),(0,0,0)); b=m.Source("b",2,(1,0,0),(0,0,0)); c=m.Source("c",3,(0,0,0),(0,0,0))
        e=m.Event("e",2,("a","b"),c)
        self.assertEqual(m.replay((a,b),(e,),1),(a,b))
        self.assertEqual(m.replay((a,b),(e,),2),(c,))
        with self.assertRaises(ValueError): m.replay((a,b),(e,e),3)
    def test_covariance(self):
        self.assertAlmostEqual(m.covariance_chi2((1,1),((2,1),(1,2))),2/3)
    def test_bad_covariance(self):
        with self.assertRaises(ValueError): m.covariance_chi2((1,1),((1,2),(2,1)))
    def test_convergence(self):
        d=m.convergence((1e20,1e20),((-1e5,0,0),(1e5,0,0)),((0,-1,0),(0,1,0)),10)
        self.assertGreaterEqual(d["position_delta_m"],0)
