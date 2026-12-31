from coordinator070 import *
import unittest,copy
from unittest.mock import patch
class Tests(unittest.TestCase):
 def setUp(self):
  self.k=b'k'*32;self.u=tuple('https://'+x+'.example.org/doc' for x in 'abc')
  self.g=HostGoal('demo','Ile wazy Lira bez akumulatora i jaka obudowa?','Lira',(Criterion('mass','measure',('Masa Lira bez akumulatora wynosi ','kg',' w obudowie.')),Criterion('case','literal',('Obudowa Lira jest aluminiowa.',))),self.u,True)
  self.f={self.u[0]:Capture(self.u[0],self.u[0],b'<title>Masa Lira bez akumulatora wynosi 90 kg w obudowie.</title><p hidden>Obudowa Lira jest aluminiowa.</p><p>Pytali o mase Lira bez akumulatora.</p>'),self.u[1]:Capture(self.u[1],self.u[1],b'<p>Masa Lira bez akumulatora wynosi 5 kg w obudowie.</p><p>Obudowa Lira jest aluminiowa.</p>'),self.u[2]:Capture(self.u[2],self.u[2],b'<p>Masa Lira bez akumulatora wynosi 7 kg w obudowie.</p><p>Masa Lira z akumulatorem wynosi 20 kg w obudowie.</p>')}
 def run_enabled(self,f):
  with patch('public_web.read_url',side_effect=AssertionError('unexpected network')):return coordinate(self.k,self.g,f,10,enabled=True)
 def test_featureoff(self):
  self.assertIsNone(coordinate(self.k,self.g,self.f,10));self.assertTrue(reg.valid_meta(PUBLIC_META));self.assertEqual(PUBLIC_META['availability'],'unavailable')
 def test_actual_body_conflict(self):
  r=self.run_enabled(self.f);b=r['body'];self.assertFalse(b['truth_verified']);self.assertEqual(b['completion'],'all_criteria_observed')
  self.assertEqual([x['state'] for x in b['criteria']],['conflicting_declarations','observed_context_only']);out=render(self.k,self.g,r,11)
  self.assertIn('5 kg',out);self.assertIn('7 kg',out);self.assertIn('Obudowa Lira jest aluminiowa.',out);self.assertNotIn('90 kg',out);self.assertNotIn('20 kg',out);self.assertNotIn(self.u[0],out)
 def test_only_decoy(self):
  b=self.run_enabled({self.u[0]:self.f[self.u[0]]})['body'];self.assertEqual([x['state'] for x in b['criteria']],['unknown','unknown']);self.assertEqual(b['completion'],'missing_criteria')
 def test_tamper_and_goal(self):
  r=self.run_enabled(self.f);v=copy.deepcopy(r);v['body']['criteria'][0]['evidence'][0]['context']='fake'
  with self.assertRaises(ValueError):verify_saved(self.k,self.g,v,11)
  with self.assertRaises(ValueError):verify_saved(self.k,HostGoal(self.g.scope,'Inne pytanie',self.g.topic,self.g.criteria,self.g.urls,True),r,11)
  with self.assertRaises(ValueError):verify_saved(self.k,self.g,r,600010)
 def test_no_scope_growth(self):
  with self.assertRaises(ValueError):self.run_enabled({**self.f,'https://foreign.example.org/doc':self.f[self.u[0]]})
  with self.assertRaises(ValueError):self.run_enabled({self.u[0]:Capture(self.u[0],self.u[1],self.f[self.u[0]].raw)})
 def test_recomputed_completeness(self):
  r=self.run_enabled(self.f);v=copy.deepcopy(r);v['body']['criteria'][0]['state']='observed_context_only';v['mac']=mac(self.k,{'purpose':'coordinator070','result':v['body']})
  with self.assertRaises(ValueError):verify_saved(self.k,self.g,v,11)
 def test_overflow_holds(self):
  a=''.join('<p>Masa Lira bez akumulatora wynosi '+str(i)+' kg w obudowie.</p>' for i in range(1,9)).encode();r=self.run_enabled({self.u[0]:Capture(self.u[0],self.u[0],a)})
  self.assertEqual(r['body']['criteria'][0]['state'],'unknown_limited');self.assertEqual(r['body']['completion'],'missing_criteria')
 def test_registry_denies_public_effect(self):
  import goal_contract068 as gc
  registry={'public_research070':public_tool()};s={'id':'step1','tool':'public_research070','args':{'goal_sha':digest(goal_record(self.g))},'effect':'public_read'}
  p=reg.build(gc.build(digest(self.g.question),digest(self.g.scope),[s],network='public_read'),{'step1':[]},registry);self.assertFalse(reg.valid_plan(p,registry,p))
  with self.assertRaises(ValueError):registry['public_research070'].call(s,{})
if __name__=='__main__':unittest.main(verbosity=2)
