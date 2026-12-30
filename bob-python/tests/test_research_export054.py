import unittest
from research_export054 import requested,report
class TestExport(unittest.TestCase):
 def test_manifest(self):
  self.assertTrue(requested("Zapisz listę źródeł"))
  a={"kind":"research","research_query":"fotosynteza","research_all":[
      {"kind":"web","url":"https://example.org/a","excerpts":["sensitive raw page"],"read_at_epoch_ms":1700000000000},
      {"kind":"web","url":"https://example.org/a","excerpts":["duplicate"]},
      {"kind":"web","url":"http://127.0.0.1/x","excerpts":["private"]},
      {"kind":"web","url":"https://example.net/b","excerpts":[]}]}
  t=report(a)
  self.assertIn("Liczba potwierdzonych odczytów: 1",t)
  self.assertIn("[S1] https://example.org/a",t)
  self.assertIn("2023-11-14 22:13:20 UTC",t)
  for s in ("sensitive","private","example.net","duplicate","127.0.0.1"):self.assertNotIn(s,t)
 def test_no_context(self):
  for x in (None,{},{"kind":"project_read"},{"kind":"research","research_query":"q"}):self.assertIsNone(report(x))
