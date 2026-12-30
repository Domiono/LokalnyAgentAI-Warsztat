import unittest
import obj_audit059 as o
from obj_fixture059 import FILES
class Obj(unittest.TestCase):
 def test_ranges(self):
  r=o.report(FILES['model.obj'].decode())
  self.assertIn('v 3, vt 1, vn 1',r)
  self.assertIn('poprawnym zakresem indeksów 2, błędne 3',r)
  self.assertIn('ścian poprawnych zakresowo (n−2): 2',r)
 def test_held(self):
  with self.assertRaises(ValueError):o.report('invalid')
  with self.assertRaises(ValueError):o.report('v 1 2 3\\')
  self.assertEqual('model.obj',o.request('Sprawdź model OBJ w pliku model.obj'))
