import unittest,tool_catalog058 as c
class Catalog(unittest.TestCase):
 def test_latest(self):
  self.assertEqual(c.request("Pokaż nowe polecenia 0.61"),"latest:menu")
  rows=[]
  for item in c.rows("latest:menu"):
   cat=c.request(item["message"])
   self.assertTrue(cat.startswith("latest:"))
   selected=c.current(c.anchor(cat));self.assertLessEqual(len(selected),8);rows.extend(selected)
  self.assertEqual(len(rows),20)
  self.assertEqual(len({x["message"] for x in rows}),20)
  self.assertTrue(any("Sprawdź UV" in x["message"] for x in rows))
  self.assertEqual(c.request("Pokaż nowe polecenia 0.60"),"new:menu")
  self.assertEqual(len(c.rows("new:github")),2)
