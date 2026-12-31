import tempfile,unittest,copy
from unittest.mock import patch
import gui,web_search,public_web,research_independent068 as m
from agent import Workspace,Memory
from research_independent_fixture068 import *
class NoModel:
 def complete(self,*a):raise AssertionError
class Independent068(unittest.TestCase):
 def test_state_same_publisher_follow_actual_refs_only(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});a=s.chat.last_anchor();self.assertEqual(a["sources"],URLS);self.assertEqual(a["source_synthesis068"]["state"],"single")
    self.assertEqual([[r["url"] for r in row["external_refs068"]] for row in a["read_sources"]],[[REFS[0]],[REFS[1]]])
    self.assertEqual(rd.call_count,2);self.assertEqual(get.call_count,1)
    two=s.action("chat_send",{"text":FOLLOW});b=s.chat.last_anchor();self.assertEqual(b["sources"],URLS+REFS);self.assertEqual(b["read_sources"][:2],a["read_sources"]);self.assertIn(EXPECTED,two["answer"]);self.assertIn("Deklarowane wspólne pochodzenie z [S1], [S2]",two["answer"]);self.assertIn(DISTINCT,two["answer"]);self.assertNotIn(TRAP,two["answer"])
    three=s.action("chat_send",{"text":FOLLOW});self.assertIn(m.NO_LINKS,three["answer"])
    self.assertEqual([x.args[0] for x in rd.call_args_list],URLS+REFS);self.assertEqual(get.call_count,1)
   mem.db.close()
 def test_never_hidden_nav_unsafe_or_unobserved_context(self):
  p=read(URLS[0]);self.assertEqual([v["url"] for v in p["external_refs068"]],[REFS[0]])
  r={"kind":"web","url":URLS[0],"excerpts":[BASE[0]],"citation_indexes":[0],"external_refs068":p["external_refs068"]}
  a={"kind":"research","research_query":QUERY,"sources":[URLS[0]],"read_sources":[r]}
  self.assertEqual(m.candidates(a,QUERY),[])
  r["excerpts"].append(CONTEXT[0]);r["body_indexes"]=[0,1];self.assertEqual(m.candidates(a,QUERY),[(REFS[0],1,"badanie fotosyntezy")])
  b=copy.deepcopy(a);b["research_direct"]=[URLS[0],URLS[1]]
  with patch.object(public_web,"read_url",side_effect=AssertionError("unexpected")) as rd:self.assertIn(m.HOLD,m.run(b)[0]);rd.assert_not_called()
