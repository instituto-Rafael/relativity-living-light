import unittest
from rx import evolving_sources_v4 as m
class EventTests(unittest.TestCase):
    def test_budget(self):
        mass,v=m.merger_budget(2,3,(3,0,0),(-2,0,0),0,(0,0,0),0,(0,0,0))
        self.assertEqual((mass,v),(5,(0,0,0)))
    def test_loss(self):
        with self.assertRaises(ValueError): m.merger_budget(1,1,(0,0,0),(0,0,0),3,(0,0,0),0,(0,0,0))
    def test_lens(self):
        a,b=m.point_images(0,2)
        self.assertEqual((a,b),(2,-2))
    def test_strong(self):
        with self.assertRaises(ValueError): m.point_lens(1e30,1)
