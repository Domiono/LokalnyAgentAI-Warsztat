import unittest
import research,public_web
class Coverage(unittest.TestCase):
 def test_partial(self):
  urls=['https://example.org/a','https://example.net/b','https://example.com/c','https://example.net/d','https://example.edu/e']
  rows=[{"url":u} for u in urls]
  def read(u):
   if u.endswith('/b'): raise public_web.RateLimit("synthetic 429")
   if u.endswith('/c'): raise OSError("private diagnostics")
   if u.endswith('/e'): return public_web.extract(b"<title>Other</title><p>Unrelated generic sentence with sufficient textual length.</p>",u)
   return public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)
  text,links,anchors=research.run("fotosynteza","fotosynteza",search=lambda q:{"provider":"fixture","links":rows},reader=read)
  self.assertEqual(links,[urls[0]])
  self.assertIn("4/5 możliwych odczytów, 1 pasujących stron",text)
  self.assertIn("limit 1, błąd odczytu 1, brak pasującej treści 1",text)
  self.assertIn("Bez próby odczytu: 1",text);self.assertNotIn("private diagnostics",text)
  for u in urls[1:]:self.assertNotIn(u,text)
 def test_no_evidence(self):
  def read(u):raise OSError()
  t,l,a=research.run("fotosynteza","fotosynteza",search=lambda q:{"provider":"fixture","links":[{"url":"https://example.org/a"}]},reader=read)
  self.assertEqual(l,[]);self.assertIn("Nie potwierdzam odpowiedzi",t);self.assertIn("błąd odczytu 1",t)
if __name__=="__main__":unittest.main()
