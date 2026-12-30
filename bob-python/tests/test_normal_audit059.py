import unittest
import normal_audit059 as n
from normal_audit_fixture059 import FILES
class NormalAudit(unittest.TestCase):
 def test_counts(self):
  r=n.report(FILES['normals.png'])
  self.assertIn('sprawdzone piksele 5; długość 0,9–1,1: 2, za krótkie 1, za długie 2',r)
  self.assertIn('bliskie zeru (<0,2): 1, ujemne Z: 1',r)
  self.assertIn('przezroczyste 1, częściowo przezroczyste wliczone 1',r)
 def test_held(self):
  with self.assertRaises(ValueError):n.report(FILES['gray.png'])
  self.assertEqual('normals.png',n.request('Sprawdź wektory mapy normalnej RGB w pliku normals.png'))
