import tempfile,unittest,copy
from unittest.mock import patch
from research_facetmemory_fixture068 import *
import web_search,research_refine061 as refine,research_facetmemory068 as memory
class FacetMemory068(unittest.TestCase):
 def test_state_switch_back_to_prior_captures(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as td:
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as get,patch.object(public_web,"read_url",side_effect=read) as rd:
    one=s.action("chat_send",{"text":Q});self.assertEqual(one["history"][-1]["sources"],URLS[:1])
    two=s.action("chat_send",{"text":MISS});self.assertIn(BODY[2],two["answer"])
    three=s.action("chat_send",{"text":FOLLOW});self.assertIn(EXPECTED,three["answer"]);self.assertIn(BODY[1],three["answer"]);self.assertEqual(three["history"][-1]["sources"],URLS[:1])
    four=s.action("chat_send",{"text":MISS});self.assertIn(EXPECTED,four["answer"]);self.assertIn(BODY[2],four["answer"]);self.assertEqual(four["history"][-1]["sources"],URLS[1:])
    self.assertEqual([x.args[0] for x in get.call_args_list],[QUERY,QUERY2]);self.assertEqual([x.args[0] for x in rd.call_args_list],URLS)
   mem.db.close()
 def test_never_cross_topic_or_retain_reread(self):
  def snap(query,url,body):
   return {"kind":"research","research_topic061":QUERY,"research_query":query,"sources":[url],"read_sources":[{"kind":"web","url":url,"excerpts":[body],"citation_indexes":[0],"body_indexes":[0]}]}
  old=snap(QUERY,URLS[0],BODY[1]);fresh=snap(QUERY2,URLS[1],BODY[2]);plan=(QUERY,QUERY2,None)
  memory.carry(old,fresh,plan);self.assertEqual(len(fresh[memory.KEY]),1)
  other=copy.deepcopy(fresh);other[memory.KEY][0]["research_topic061"]="inny temat";self.assertIsNone(memory.restore(other,(QUERY,QUERY+" licencja",None)))
  broken=copy.deepcopy(fresh);broken[memory.KEY][0]["read_sources"][0]["citation_indexes"]=[9];self.assertIsNone(memory.restore(broken,(QUERY,QUERY+" licencja",None)))
  reread=snap(QUERY2,URLS[0],BODY[2]);memory.carry(old,reread,plan);self.assertNotIn(memory.KEY,reread)
  self.assertIsNone(memory.restore(fresh,(QUERY,QUERY+" licencja","example.com")))
