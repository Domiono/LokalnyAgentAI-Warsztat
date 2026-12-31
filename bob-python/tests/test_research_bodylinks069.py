import unittest,tempfile
from unittest.mock import patch
import gui,web_search,public_web
from agent import Workspace,Memory
import research_bodylinks_fixture069 as f
class BodyLinks(unittest.TestCase):
 def test_actual_body_scope_and_no_fabricated_link_context(self):
  import research,research_more054,research_linkfacet067,research_refine061
  page=f.read(f.URLS[0]);self.assertEqual(len(page["links"]),8)
  self.assertEqual(page["internal_refs069"],[{"url":f.URLS[1],"label":"pełna licencja projektu","context":f.CONTEXT}])
  _,urls,rows=research.run(f.Q,f.QUERY,reader=f.read,search=f.search,prefer_full=True)
  a=research_more054.anchor(f.QUERY,urls,rows)
  plan=research_refine061.plan(a,"licencja");self.assertEqual(research_linkfacet067.candidates(a,plan,"licencja")[0][0],f.URLS[1])
  a["read_sources"][0]["internal_refs069"][0]["context"]="Fałszywy wymyślony opis pełna licencja projektu."
  self.assertEqual(research_linkfacet067.candidates(a,plan,"licencja"),[])
 def test_actual_dispatch(self):
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=f.search) as s,patch.object(public_web,"read_url",side_effect=f.read) as r:
    state.action("chat_send",{"text":f.Q});result=state.action("chat_send",{"text":f.FOLLOW})
    self.assertIn(f.EXPECTED,result["answer"]);self.assertIn(f.BODY[1],result["answer"]);self.assertEqual(result["history"][-1]["sources"],f.URLS[1:])
    self.assertEqual(s.call_count,1);self.assertEqual([x.args[0] for x in r.call_args_list],f.URLS)
   mem.db.close()
if __name__=="__main__":unittest.main()
