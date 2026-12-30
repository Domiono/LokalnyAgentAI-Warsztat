import unittest
from unittest.mock import patch
from direct_compare055 import requested,run,anchor
from public_web import extract
class TestDirectCompare(unittest.TestCase):
 def test_direct(self):
  u,v="https://example.org/a","https://example.net/b"
  self.assertEqual(requested(f"Porównaj strony {u} i {v} pod kątem fotosyntezy"),(u,v,"fotosyntezy"))
  self.assertEqual(requested(f"Porównaj strony {u} i {u} pod kątem fotosyntezy"),("","",""))
  reads=[]
  def read(url):
   reads.append(url);return extract(b"<p>Fotosynteza zmienia energie swiatla na energie chemiczna.</p>",url)
  with patch("public_web.read_url",read),patch("web_search.search") as search:
   result,links,sources=run(u,v,"fotosynteza")
   self.assertEqual(reads,[u,v]);self.assertEqual(links,[u,v]);self.assertIn("Dwa wskazane adresy",result);search.assert_not_called()
   self.assertEqual(anchor(u,v,"fotosynteza",links,sources)["research_direct"],[u,v])
 def test_partial(self):
  u,v="https://example.org/a","https://example.net/b"
  def read(url):
   if url==v:raise ValueError("blocked")
   return extract(b"<p>Fotosynteza zmienia energie swiatla na energie chemiczna.</p>",url)
  with patch("public_web.read_url",read):
   result,links,sources=run(u,v,"fotosynteza");self.assertEqual(links,[u]);self.assertIn("porównanie jest niepełne",result)
