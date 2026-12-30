import unittest
import godot_masks059 as t
from godot_masks_fixture059 import FILES
class Masks(unittest.TestCase):
 def test_directions(self):
  raw=FILES['masks.tscn'].decode();s=t.report(raw,'Player','Prop');self.assertIn('Maska Player × warstwa Prop: 2147483648 — zgodne bity',s);self.assertIn('Maska Prop × warstwa Player: 0 — brak wspólnych bitów',s)
  with self.assertRaises(ValueError):t.report(raw,'Player','Missing')
  with self.assertRaises(ValueError):t.report(raw,'Player','Player')
 def test_request(self):self.assertEqual(t.request('Sprawdź maski kolizji Player i Prop w scenie masks.tscn'),('Player','Prop','masks.tscn'))
