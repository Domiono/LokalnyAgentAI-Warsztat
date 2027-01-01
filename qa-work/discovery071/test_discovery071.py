"""Final actual candidate visible source/citation checks, no new public network."""
import unittest,json
import discovery_probe071 as probe,locked_discovery071 as locked,unseen_discovery071 as unseen,adversarial_discovery071 as adversarial,final_unseen_discovery071 as final_unseen
class T(unittest.TestCase):
 def test_locked_corpus(self):
  allcases=locked.CASES+unseen.CASES+adversarial.CASES+final_unseen.CASES;results=list(probe.runs(allcases))
  for c,r in zip(allcases,results):
   with self.subTest(id=c.id):
    self.assertEqual([x['url'] for x in r['links']],list(c.expected_urls));self.assertEqual(set(r['typed_sources']),set(c.expected_urls));self.assertEqual(set(r['typed_values']),set(c.expected_values));self.assertNotIn('900 MiB',r['typed_values']);self.assertEqual(len(r['typed_trace']),1+len(c.expected_urls));self.assertEqual(r['state'],'held' if c.hold else 'received');self.assertEqual(r['typed_state'],'unavailable' if c.hold else 'received')
    if c.hold:self.assertEqual(r['ordinary'],None)
    else:self.assertEqual(set(r['ordinary']['sources']),set(c.expected_urls));self.assertEqual(len(r['ordinary_trace']),1+len(c.expected_urls))
    if c.id in ('D05','U03','F04'):self.assertFalse(any('FAKE' in x['label'] or 'NIEWIDOCZNY' in x['label'] or 'FAKE' in x['snippet'] for x in r['links']))
  print('FINAL='+json.dumps(results,ensure_ascii=False))
if __name__=='__main__':unittest.main(verbosity=2)
