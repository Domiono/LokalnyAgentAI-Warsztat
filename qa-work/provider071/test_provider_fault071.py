"""Exact candidate acceptance proof; original baseline results retained separately."""
import unittest,json
from provider_fault_probe071 import run
from provider_scope_extra071 import run as extras
from typed_provider_fault071 import run as typed_run
class Test(unittest.TestCase):
 def test_locked_transport(self):
  rows=run();valid={'complete','complete_chunk'}
  for x in rows:
   with self.subTest(case=x['id']):
    if x['id']=='local_only':self.assertEqual(x['general']['trace'],[]);self.assertEqual(x['fallback']['trace'],[]);continue
    if x['id']=='github429_wiki':self.assertEqual([r['host'] for r in x['fallback']['trace']],['html.duckduckgo.com','api.github.com','pl.wikipedia.org']);self.assertIn('repozytoria GitHub niedostępne',x['fallback']['provider']);continue
    a=x['general'];b=x['fallback'];ok=x['id'] in valid
    self.assertEqual(a['state'],'received' if ok else 'held');self.assertEqual(len(a['trace']),1)
    self.assertEqual([r['host'] for r in b['trace']],['html.duckduckgo.com']+([] if ok else ['pl.wikipedia.org']))
    self.assertEqual(b['urls'],['https://reference.example.org/guide'] if ok else ['https://pl.wikipedia.org/wiki/Testowy_artykul'])
    if not ok:self.assertIn('Wyszukiwanie ogólne niedostępne',b['provider'])
    if x['id']=='rate_limit':self.assertEqual(x['repeat_general']['trace'],[]);self.assertEqual(x['repeat_general']['state'],'held')
  print('LOCKED='+json.dumps(rows,ensure_ascii=False))
 def test_provider_scope(self):
  rows=extras();self.assertEqual([x['state'] for x in rows],['held','held','held','received']);self.assertEqual(rows[-1]['urls'],['https://github.com/example/public-example']);self.assertTrue(all(len(x['trace'])==1 for x in rows));print('EXTRA='+json.dumps(rows,ensure_ascii=False))
 def test_typed_no_fallback_or_false_evidence(self):
  a,b,c=typed_run();self.assertEqual(a['search_state'],'unavailable');self.assertEqual(a['criteria'][0]['state'],'unknown');self.assertEqual(a['attempts'],[]);self.assertEqual([r['host'] for r in a['trace']],['html.duckduckgo.com']);self.assertEqual([e['value'] for e in b['criteria'][0]['evidence']],['64 MiB']);self.assertEqual(b['criteria'][0]['state'],'single_publisher_domain');self.assertEqual([r['host'] for r in b['trace']],['html.duckduckgo.com','rate.example.org','redirect.example.org','trunc.example.org','valid.example.org']);self.assertFalse(a['truth'] or b['truth'] or a['current'] or b['current']);self.assertEqual(c['trace'],[]);print('TYPED='+json.dumps([a,b,c],ensure_ascii=False))
if __name__=='__main__':unittest.main(verbosity=2)
