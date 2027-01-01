"""Synthetic receipt tests plus untouched earlier corpus, no real public access."""
import unittest,json
import discovery_probe071 as probe,inert_sponsor071 as new,locked_discovery071 as locked,unseen_discovery071 as unseen,adversarial_discovery071 as adversarial,final_unseen_discovery071 as final_unseen
class T(unittest.TestCase):
 def test_new(self):
  results=list(probe.runs(new.CASES))
  for c,r in zip(new.CASES,results):
   with self.subTest(case=c.id):
    self.assertEqual([x['url'] for x in r['links']],list(c.expected_urls));self.assertEqual(set(r['typed_sources']),set(c.expected_urls));self.assertEqual(set(r['typed_values']),set(c.expected_values));self.assertEqual(len(r['typed_trace']),1+len(c.expected_urls));self.assertEqual(r['state'],'held' if c.hold else 'received');self.assertEqual(r['typed_state'],'unavailable' if c.hold else 'received');self.assertFalse(any('FAKE' in x['label'] or 'FAKE' in x['snippet'] for x in r['links']))
    if c.hold:self.assertIsNone(r['ordinary'])
    else:self.assertEqual(set(r['ordinary']['sources']),set(c.expected_urls));self.assertEqual(len(r['ordinary_trace']),1+len(c.expected_urls))
  print('NEW='+json.dumps(results,ensure_ascii=False))
if __name__=='__main__':unittest.main(verbosity=2)
