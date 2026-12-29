import unittest
import research,public_web
class ResearchFallbackTests(unittest.TestCase):
 def test_alternate_results_after_failed_reads(self):
  urls=['https://example.org/a','https://example.net/b','https://example.com/c','https://example.edu/d','https://example.info/e','https://example.gov/f'];seen=[]
  def read(u):
   seen.append(u)
   if u in urls[:2]:raise ValueError("unavailable")
   return public_web.extract(b"<title>Solar mechanism</title><p>Solar energy conversion uses a photovoltaic cell and produces electrical current.</p>",u)
  text,links,sources=research.run("Co to jest solar?","solar",search=lambda _:{'provider':'fixtures','links':[{'url':u} for u in urls]},reader=read)
  self.assertEqual(seen,urls[:5]);self.assertEqual(links,urls[2:5]);self.assertEqual(len(sources),3)
  self.assertNotIn(urls[0],text);self.assertNotIn(urls[1],text)
 def test_stop_after_three_successes_and_no_same_host_rate_limit_retry(self):
  urls=['https://example.org/a','https://example.org/b','https://example.net/c','https://example.com/d','https://example.edu/e'];seen=[]
  def read(u):
   seen.append(u)
   if u.startswith('https://example.org/'):raise public_web.RateLimit("synthetic 429")
   return public_web.extract(b"<p>Solar energy conversion uses photovoltaic cells in this source.</p>",u)
  _,links,_=research.run("solar","solar",search=lambda _:{'links':[{'url':u} for u in urls]},reader=read)
  self.assertEqual(seen,[urls[0],urls[2],urls[3],urls[4]]);self.assertEqual(links,urls[2:])
