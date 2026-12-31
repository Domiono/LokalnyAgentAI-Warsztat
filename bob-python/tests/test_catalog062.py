import unittest,tool_catalog058 as c
class Catalog(unittest.TestCase):
 def test_latest(self):
  self.assertEqual(c.request("Pokaż nowe polecenia 0.62"),"batch62:menu")
  rows=[]
  for item in c.rows("batch62:menu"):
   cat=c.request(item["message"])
   self.assertTrue(cat.startswith("batch62:"))
   selected=c.current(c.anchor(cat));self.assertLessEqual(len(selected),8);rows.extend(selected)
  self.assertEqual(len(rows),20)
  self.assertEqual(len({x["message"] for x in rows}),20)
  self.assertTrue(any("punkt kontrolny" in x["message"] for x in rows))
