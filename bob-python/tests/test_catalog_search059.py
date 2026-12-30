import unittest
import tool_catalog058 as t
import catalog_search059 as c
class Catalog(unittest.TestCase):
 def test_search(self):
  p=t.request('Znajdź polecenia do kolizji Godot');r=t.rows(p);self.assertTrue(any(x['label']=='Maski kolizji Godot' for x in r));self.assertTrue(any(x['label']=='Kształty kolizji Godot' for x in r));self.assertEqual(t.current(t.anchor(p)),r)
  p=t.request('Znajdź polecenia do WebP');self.assertEqual(t.rows(p)[0]['label'],'Metadane obrazów WebP')
  self.assertEqual(t.rows(t.request('Znajdź polecenia do haslo')),[]);self.assertEqual(t.rows(t.request('Znajdź polecenia do qqqxyz')),[])
 def test_legacy_and_limits(self):
  self.assertEqual(t.request('Pokaż polecenia'),'menu');self.assertLessEqual(len(t.rows('search:godot')),8);self.assertFalse(t.rows('search:login password'));self.assertEqual(len(c.ROWS),19)
