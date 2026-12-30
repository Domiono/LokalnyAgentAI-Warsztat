import unittest
from unittest.mock import patch
from site_research055 import request,run,anchor,matches
from public_web import extract
class TestSite(unittest.TestCase):
 def test_scope_and_continuation(self):
  self.assertEqual(request("Znajdź na stronie example.org fotosyntezę"),("example.org","fotosyntezę"))
  self.assertEqual(request("Poszukaj fotosyntezy w witrynie www.example.org"),("example.org","fotosyntezy"))
  self.assertEqual(request("Znajdź na stronie example.org token"),("",""))
  self.assertFalse(matches("https://example.org.evil.com/x","example.org"))
  calls=[]
  def search(q):
   calls.append(q);return {"links":[{"url":"https://example.org/a"},{"url":"https://example.net/a"},{"url":"https://www.example.org/b"}]}
  reads=[]
  def reader(u):
   reads.append(u);return extract(b"<p>Fotosynteza zmienia energie swiatla na energie chemiczna.</p>",u)
  with patch("web_search.general_html",search),patch("public_web.read_url",reader):
   answer,links,sources=run("example.org","fotosynteza")
   self.assertEqual(links,["https://example.org/a","https://www.example.org/b"])
   self.assertIn("Badam tylko domenę example.org",answer);self.assertEqual(calls,["site:example.org fotosynteza"]);self.assertEqual(reads,links)
   self.assertEqual(anchor("example.org","fotosynteza",links,sources)["research_site"],"example.org")
   run("example.org","fotosynteza",exclude=links);self.assertEqual(len(reads),2)
 def test_failed_scope_no_fallback(self):
  with patch("web_search.general_html",side_effect=ValueError("blocked")),patch("web_search.search") as fallback:
   answer,links,sources=run("example.org","fotosynteza");self.assertFalse(links);fallback.assert_not_called();self.assertIn("Nie będę zgadywać",answer)
