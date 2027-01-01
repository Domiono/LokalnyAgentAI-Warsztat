import unittest,json,copy,hashlib
from revision_probe071 import Harness,CASES
from public_evidence070 import digest,span
from browser_revision071 import offer,execute,verify
import turn_ceiling071 as ceiling
class Test(unittest.TestCase):
 def test_locked_unknown_sources(self):
  with Harness() as h:
   results=[]
   for c in CASES:
    with self.subTest(case=c.id):
     r,pin,new=h.open_pair(c);baseline=h.baseline(r,pin,new,c);old=copy.deepcopy(r.pins);cur=copy.deepcopy(r.current)
     with ceiling.scope(ceiling.Mode.LOCAL_ONLY):
      with self.assertRaises(ValueError):offer(r,pin['receipt_id'],new['id'],c.question,c.criteria,explicit_event=True)
      p=offer(r,pin['receipt_id'],new['id'],c.question,c.criteria,explicit_event=True,enabled=True)
      self.assertEqual(len(h.server.trace),2)
      with self.assertRaises(ValueError):execute(r,p['token'],p['plan_sha'],enabled=True)
      out=execute(r,p['token'],p['plan_sha'],explicit_event=True,enabled=True);self.assertTrue(verify(r,p['plan'],c.question,c.criteria,out));b=out['body'];self.assertEqual([x['state'] for x in b['criteria']],list(c.expected));self.assertEqual(b['before']['raw_sha'],hashlib.sha256(c.before).hexdigest());self.assertEqual(b['after']['raw_sha'],hashlib.sha256(c.after).hexdigest());self.assertEqual(b['same_body_bytes'],c.before==c.after);self.assertEqual(b['before']['captured_ms'],1000);self.assertEqual(b['after']['captured_ms'],1100);self.assertTrue(all(b[k] is False for k in ('network_attempted','truth_verified','complete_page_verified','independent_sources_confirmed')));self.assertNotIn('90 MiB',json.dumps(b,ensure_ascii=False));
      for crit in b['criteria']:
       for side,rp in [('before',old[0]['receipt']),('after',cur['capture070'])]:
        for item in crit[side]:
         ref=item['ref'];self.assertEqual(item['receipt_id'],digest(rp));self.assertEqual(ref,span(rp,ref['source'],ref['row'],ref['start'],ref['end']));self.assertEqual(item['context'],rp['body']['sources'][0]['rows'][ref['row']])
      with self.assertRaises(ValueError):execute(r,p['token'],p['plan_sha'],enabled=True,explicit_event=True)
     self.assertEqual(r.pins,old);self.assertEqual(r.current,cur);self.assertEqual(len(h.server.trace),2);results.append({'id':c.id,'baseline':baseline,'candidate':b,'trace':h.server.trace})
   print('RESULTS='+json.dumps(results,ensure_ascii=False))
 def test_stale_tamper_expiry_and_exact_owner(self):
  with Harness() as h:
   c=CASES[0];r,pin,e=h.open_pair(c);p=offer(r,pin['receipt_id'],e['id'],c.question,c.criteria,explicit_event=True,enabled=True);q=offer(r,pin['receipt_id'],e['id'],c.question,c.criteria,explicit_event=True,enabled=True)
   with self.assertRaises(ValueError):execute(r,p['token'],p['plan_sha'],enabled=True,explicit_event=True)
   from coordinator070 import Criterion
   for question,criteria in [(' ',c.criteria),(c.question,(Criterion('bad','literal',(' ',)),)),(c.question,(Criterion('bad','literal',('\n',)),))]:
    self.assertRaises(ValueError,offer,r,pin['receipt_id'],e['id'],question,criteria,explicit_event=True,enabled=True);self.assertEqual(r.pending['token'],q['token'])
   self.assertEqual(r.pending['token'],q['token']);t=execute(r,q['token'],q['plan_sha'],enabled=True,explicit_event=True);bad=copy.deepcopy(t);bad['body']['criteria'][0]['before'][0]['context']='forged';self.assertRaises(ValueError,verify,r,q['plan'],c.question,c.criteria,bad)
   p=offer(r,pin['receipt_id'],e['id'],c.question,c.criteria,explicit_event=True,enabled=True);old=copy.deepcopy(r.pins);r.pins[0]['receipt']['body']['sources'][0]['rows'][0]='forged';self.assertRaises(ValueError,execute,r,p['token'],p['plan_sha'],enabled=True,explicit_event=True);r.pins=old;h.now=1000+600000;self.assertRaises(ValueError,execute,r,p['token'],p['plan_sha'],enabled=True,explicit_event=True);self.assertEqual(len(h.server.trace),2)
   h.now=1200;r,pin,e=h.open_pair(c);p=offer(r,pin['receipt_id'],e['id'],c.question,c.criteria,explicit_event=True,enabled=True);r.action(None,{'op':'back','id':e['id']});self.assertRaises(ValueError,execute,r,p['token'],p['plan_sha'],explicit_event=True,enabled=True);self.assertEqual(len(h.server.trace),2)
   r,pin,e=h.open_pair(c);p=offer(r,pin['receipt_id'],e['id'],c.question,c.criteria,explicit_event=True,enabled=True);h.state.chat.pilot_owner_epoch070+=1;self.assertRaises(ValueError,execute,r,p['token'],p['plan_sha'],explicit_event=True,enabled=True);self.assertEqual(len(h.server.trace),2)
if __name__=='__main__':unittest.main(verbosity=2)
