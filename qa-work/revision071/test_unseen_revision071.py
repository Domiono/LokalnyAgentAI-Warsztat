import json,unittest,copy
from revision_probe071 import Harness
from unseen_revision_cases071 import CASES
from browser_revision071 import offer,execute,verify
from public_evidence070 import span,digest
from urllib.parse import urlsplit
from dataclasses import replace
import turn_ceiling071 as ceiling,public_web
class T(unittest.TestCase):
 def test_locked_extra(self):
  with Harness() as h:
   for c in CASES:
    with self.subTest(case=c.id):
     r,p,e=h.open_pair(c);baseline=h.baseline(r,p,e,c)
     with ceiling.scope(ceiling.Mode.LOCAL_ONLY):
      plan=offer(r,p['receipt_id'],e['id'],c.question,c.criteria,explicit_event=True,enabled=True);receipt=execute(r,plan['token'],plan['plan_sha'],explicit_event=True,enabled=True);self.assertTrue(verify(r,plan['plan'],c.question,c.criteria,receipt));b=receipt['body'];self.assertEqual([x['state'] for x in b['criteria']],list(c.expected));self.assertEqual(len(h.server.trace),2)
      if c.id=='V11':self.assertEqual(b['before']['row_count'],24);self.assertEqual(b['after']['row_count'],24);self.assertEqual(b['criteria'][0]['before'],[]);self.assertEqual(b['criteria'][0]['after'],[])
      if c.id=='V14':
       for side,rp in [('before',r.pins[0]['receipt']),('after',r.current['capture070'])]:
        x=b['criteria'][1][side][0];ref=x['ref'];self.assertEqual(x['context'][ref['start']:ref['end']],'Tryb Aurora');self.assertEqual(ref,span(rp,ref['source'],ref['row'],ref['start'],ref['end']))
      print('EXTRA='+json.dumps({'id':c.id,'baseline':baseline,'body':b,'trace':h.server.trace},ensure_ascii=False))
 def test_same_resource_alias_not_exact_url(self):
  c=CASES[0]
  with Harness() as h:
   r,p,e=h.open_pair(c);alias=c.url.replace('https://','https://').replace('.example.org/','.example.org:443/');self.assertEqual(public_web.validate(c.url),public_web.validate(alias));h.now+=100;new=r.open(alias)['entry'];self.assertEqual(len(h.server.trace),3);self.assertRaises(ValueError,offer,r,p['receipt_id'],new['id'],c.question,c.criteria,explicit_event=True,enabled=True);self.assertEqual(len(h.server.trace),3)
if __name__=='__main__':unittest.main(verbosity=2)
