import unittest
from public_web import extract,RateLimit
from research_refresh054 import run,request,target
from page_evidence import anchor
class Refresh(unittest.TestCase):
 def test_refresh(self):
  u="https://example.org/a";old=anchor(extract(b"<title>Fotosynteza</title><p>Fotosynteza stary fragment zawiera kilka wyrazow dla testu.</p>",u))
  old["read_at_epoch_ms"]=1700000000000
  a={"kind":"research","sources":[u],"read_sources":[old]};calls=[]
  def read(url):
   calls.append(url);return extract(b"<title>Fotosynteza</title><p>Fotosynteza nowy fragment informacyjny zawiera inne wyrazy.</p>",url)
  answer,fresh=run(a,1,read)
  self.assertEqual(calls,[u]);self.assertEqual(fresh["kind"],"web");self.assertIn("1/2",answer);self.assertIn("nowy fragment",answer);self.assertIn("To nie dowód zmiany całej strony",answer)
  self.assertEqual(request("Odśwież źródło S1"),1)
  self.assertIsNone(target(a,2));self.assertIsNone(target({"kind":"search","links":[u]},1))
  answer,kept=run(a,2,read);self.assertEqual(calls,[u]);self.assertIs(kept,a)
 def test_failed(self):
  u="https://example.org/a";a={"kind":"research","sources":[u],"read_sources":[{"kind":"web","url":u,"excerpts":["old"]}]}
  def reader(_):raise RateLimit("test")
  answer,kept=run(a,1,reader);self.assertIn("nie ponawiam automatycznie",answer);self.assertIs(kept,a)
