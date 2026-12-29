import unittest
from research_more054 import anchor,saved,requested
from research import run
class More(unittest.TestCase):
 def test_continuation(self):
  calls=[]
  urls=["https://example.org/a","https://example.net/b"]
  def search(q):return {"provider":"test","links":[{"url":x} for x in urls]}
  def read(url):
   calls.append(url);return __import__("public_web").extract(b"<html><title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p></html>",url)
  answer,links,sources=run("fotosynteza","fotosynteza",search=search,reader=read,exclude=[urls[0]])
  self.assertEqual(calls,[urls[1]]);self.assertEqual(links,[urls[1]])
  a=anchor("fotosynteza",links,sources,[urls[0]],2);self.assertEqual(saved(a),("fotosynteza",2,urls))
  answer,links,sources=run("fotosynteza","fotosynteza",search=search,reader=read,exclude=urls)
  self.assertIn("Nie znalazłem nowych adresów",answer);self.assertEqual(calls,[urls[1]])
 def test_guard(self):
  self.assertTrue(requested("Poszukaj innych źródeł"));self.assertFalse(requested("Znajdź plik źródeł"))
  self.assertIsNone(saved({"kind":"research","research_query":"token ghp_x"}))
  self.assertIsNone(saved({"kind":"project_read","research_query":"fotosynteza"}))
