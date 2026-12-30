import unittest
from public_web import extract
from page_evidence import anchor
from web_tables055 import extract as tables,result,requested
HTML=b'''<title>Catalog</title><main>
<table><tr><th>Tool</th><th>Price</th></tr><tr><td>Drill<span hidden>private</span></td><td>49 zl</td></tr><tr><td>Saw</td><td>85 zl</td></tr></table>
<table hidden><tr><td>Ignore hidden</td><td>999</td></tr><tr><td>x</td><td>y</td></tr></table>
<table><tr><td colspan="2">Merged</td></tr><tr><td>wrong</td><td>row</td></tr></table>
</main>'''
class TestTables(unittest.TestCase):
 def test_shape(self):
  self.assertTrue(requested("Pokaż tabele z tej strony"))
  x=tables(HTML);self.assertEqual(x["tables"],[[["Tool","Price"],["Drill","49 zl"],["Saw","85 zl"]]])
  self.assertEqual(x["skipped"],1)
  a=anchor(extract(HTML,"https://example.org/catalog"));r=result(a)
  for v in ("Tool | Price","Drill | 49 zl","Saw | 85 zl","Część tabel","https://example.org/catalog"):self.assertIn(v,r)
  for v in ("private","Merged","Ignore hidden","999"):self.assertNotIn(v,r)
 def test_ambiguous(self):
  a=tables(b'<table><tr><td>one</td><td>two</td></tr><tr><td>one</td></tr></table>')
  self.assertEqual(a["tables"],[]);self.assertEqual(a["skipped"],1)
  self.assertIn("Najpierw",result(None))
