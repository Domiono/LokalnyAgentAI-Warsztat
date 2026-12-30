import gzip,json,unittest,time
from unittest.mock import patch
import stackoverflow056 as s,web_search
class StackOverflow(unittest.TestCase):
 def setUp(self):s.CACHE.clear();s.BACKOFF=0
 def tearDown(self):s.CACHE.clear();s.BACKOFF=0
 def test_explicit_and_private(self):
  self.assertEqual(web_search.specialized_query('Wyszukaj w Stack Overflow Python list comprehension'),('stack','Python list comprehension'))
  self.assertTrue(web_search.ambiguous_source('Szukaj w Stack Overflow i w GitHubie Python'))
  self.assertIsNone(web_search.specialized_query('Co to jest Stack Overflow?'))
  with self.assertRaises(ValueError):s.search('password example')
 def test_gzip_and_safe_links(self):
  d={"items":[{"question_id":42,"link":"https://stackoverflow.com/questions/42/test","title":"Python &amp; list","accepted_answer_id":43},{"question_id":44,"link":"https://evil.example.com/questions/44/abc","title":"fake"},{"question_id":45,"link":"https://stackoverflow.com/questions/194/other","title":"bad ID"},{"question_id":42,"link":"https://stackoverflow.com/questions/42/test","title":"duplicate"}],"backoff":20}
  r=s.parse(gzip.compress(json.dumps(d).encode()),'gzip','Python list')
  self.assertEqual(len(r['links']),1);self.assertEqual(r['links'][0]['label'],'Python & list')
  self.assertIn('Nie odczytałem',r['links'][0]['snippet'])
  self.assertGreater(s.BACKOFF,time.monotonic())
  with self.assertRaises(ValueError):s.search('Python list')
  with self.assertRaises(ValueError):s.parse(b'\x1f\x8b','gzip','Python')
 def test_cache(self):
  s.CACHE['python list']=(time.monotonic(),{'links':[],'provider':'test'})
  with patch('public_web.pinned_ip',side_effect=AssertionError):
   self.assertIn('bez ponownego łączenia',s.search('Python list')['provider'])
