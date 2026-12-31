import unittest,tempfile
from unittest.mock import patch
from research_provenance_fixture069 import *
import web_search
class Provenance(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertEqual(state.chat.last_anchor()["sources"],SELECTED);self.assertIn(EXPECTED,result["answer"])
    self.assertTrue(all(v in result["answer"] for v in (BODY[0],BODY[3],BODY[4])))
    self.assertFalse(any(v in result["answer"] for v in (BODY[1],BODY[2],"UNVERIFIED")))
    result=state.action("chat_send",{"text":Q2});self.assertEqual(state.chat.last_anchor()["sources"],OTHER_SELECTED);self.assertIn(CONFLICT,result["answer"])
    self.assertEqual([x.args[0] for x in s.call_args_list],QUERIES);self.assertEqual([x.args[0] for x in r.call_args_list],READS)
   mem.db.close()
 def test_related_fallback_and_invalid_declarations(self):
  import research,research_provenance069 as p
  events=[]
  answer,links,rows=research.run(Q,QUERIES[0],search=lambda _:{'links':[{'url':u} for u in URLS[:3]]},reader=read,preview=events.append,prefer_full=True)
  self.assertEqual(links,URLS[:3]);self.assertIn("Wspólne deklaracje pochodzenia: 2; zachowane rezerwowo: 2.",answer)
  self.assertIn("bez numeru źródła",events[1]["text"]);self.assertNotIn("[S",events[1]["text"])
  self.assertFalse(p.related({"source_identity065":{"site_name":{"values":["Synthetic common"],"invalid":True}}},[rows[0]]))
 def test_actual_later_contrary_is_preserved(self):
  import research
  def reader(u):
   if u!=OTHER[1]:return read(u)
   source=html(u).replace(OTHER_BODY[1],OTHER_BODY[0]).replace("</body>","<p>"+OTHER_BODY[1]+"</p></body>")
   return public_web.extract(source.encode(),u)
  text,links,rows=research.run(Q2,QUERIES[1],search=search,reader=reader,prefer_full=True)
  self.assertEqual(links,OTHER_SELECTED);self.assertIn(OTHER_BODY[1],text)
  self.assertIn("Sprzeczne porównywalne wartości zachowane",text)
