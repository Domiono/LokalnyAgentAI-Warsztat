import unittest,tempfile
from unittest.mock import patch
from research_basis_fixture069 import *
import web_search
class Basis(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});first=state.chat.last_anchor()
    result=state.action("chat_send",{"text":ASK});self.assertIn(EXPECTED,result["answer"])
    self.assertTrue(all(v in result["answer"] for v in BODY));self.assertNotIn(EXTRA,result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    self.assertEqual(state.chat.last_anchor()["read_sources"],first["read_sources"])
    result=state.action("chat_send",{"text":LATER});self.assertIn(EXTRA,result["answer"])
    result=state.action("chat_send",{"text":ASK});self.assertIn(EXPECTED,result["answer"]);self.assertIn(EXTRA,result["answer"])
    self.assertTrue(all(v not in result["answer"] for v in BODY))
    state.action("chat_send",{"text":"Pokaz daty zrodel"})
    result=state.action("chat_send",{"text":ASK});self.assertIn(HOLD,result["answer"]);self.assertNotIn(EXTRA,result["answer"])
    self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,2)
   mem.db.close()
 def test_exact_source_binding(self):
  from research_basis069 import visible
  rows=[]
  for u,parts in zip(URLS,([BODY[0],EXTRA],[BODY[1]])):
   rows.append({"kind":"web","url":u,"excerpts":parts,"citation_indexes":[0],"body_indexes":list(range(len(parts)))})
  a={"kind":"research","sources":URLS,"read_sources":rows}
  for wrong in [
    '[S1] „'+BODY[1]+'”\n[S2] '+URLS[1],
    '[S1] '+URLS[1]+'\n• „'+BODY[0]+'”',
    'Niepowiązany cytat: „'+BODY[0]+'”\n[S1] '+URLS[0],
    '[S1] '+URLS[0]+'\nPublikacja: „'+BODY[0]+'”',
    '[S1] Nagłówek sekcji: „'+BODY[0]+'”',
    '[S1] i [S2] „'+BODY[0]+'”',
    '[S1] '+URLS[0]+'\nInna uwaga\n• „'+BODY[0]+'”']:
   self.assertEqual(visible(a,wrong),[],wrong)
  self.assertEqual([(i,v) for i,v,_ in visible(a,'[S1] '+URLS[0]+'\n• „'+EXTRA+'”')],[(1,EXTRA)])
  self.assertEqual([(i,v) for i,v,_ in visible(a,'Krótka definicja z odczytanej strony [S2]: „'+BODY[1]+'”')],[(2,BODY[1])])
