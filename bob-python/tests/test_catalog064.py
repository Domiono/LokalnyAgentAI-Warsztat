import unittest,tool_catalog058 as c
class Catalog(unittest.TestCase):
 def test_latest(self):
  self.assertEqual(c.request("Pokaż nowe polecenia 0.64"),"batch64:menu")
  rows=[]
  for item in c.rows("batch64:menu"):
   cat=c.request(item["message"]);self.assertTrue(cat.startswith("batch64:"))
   selected=c.current(c.anchor(cat));self.assertLessEqual(len(selected),8);rows.extend(selected)
  self.assertEqual(len(rows),20)
  self.assertEqual(len({x["message"] for x in rows}),20)
  self.assertTrue(any("działa na Androidzie" in x["message"] for x in rows))
