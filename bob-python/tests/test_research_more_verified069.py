import unittest,tempfile
from unittest.mock import patch
from research_more_verified_fixture069 import *
import web_search
class VerifiedMore(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   queries=[]
   def f(q):
    n=len(queries);queries.append(q);return search(n,q)
   def send(q):return state.action("chat_send",{"text":q})["answer"]
   with patch.object(web_search,"search",side_effect=f),patch.object(public_web,"read_url",side_effect=read) as r:
    send(Q);first=state.chat.last_anchor();self.assertEqual(first["sources"],URLS[:1])
    self.assertIn(HELD,send(MORE));a=state.chat.last_anchor()
    self.assertEqual(a["read_sources"],first["read_sources"]);self.assertEqual(a["research_seen"],URLS[:2]);self.assertEqual(a["research_round"],2)
    self.assertIn(BODIES[0],send(FOLLOW))
    self.assertIn(BODIES[2],send(MORE));a=state.chat.last_anchor();self.assertEqual(a["sources"],URLS[2:]);self.assertEqual(a["research_round"],3)
    self.assertIn(LIMIT,send(MORE));self.assertEqual(a,state.chat.last_anchor());self.assertIn(BODIES[2],send(FOLLOW))
    self.assertEqual([x.args[0] for x in r.call_args_list],URLS)
    self.assertEqual(queries,[QUERY]*3)
   mem.db.close()
 def test_provider_failure_and_scope_guards(self):
  from agent import Workspace,Memory
  import gui,research_more_verified069 as m
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=[search(0,QUERY),OSError("Synthetic provider offline")]) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});a=state.chat.last_anchor();self.assertTrue(m.requested(a))
    for k,v in [("research_site","example.com"),("research_direct",{}),("research_provider061","wiki"),("research_bundle",True),("verification_claim066","x"),("natural_matrix066",[])]:
     self.assertFalse(m.requested({**a,k:v}))
    result=state.action("chat_send",{"text":MORE})
    self.assertIn(HELD,result["answer"]);self.assertIn("Nie udało mi się uzyskać wyników",result["answer"])
    self.assertEqual(state.chat.last_anchor()["read_sources"],a["read_sources"])
    self.assertEqual(s.call_count,2);self.assertEqual(r.call_count,1)
   mem.db.close()
