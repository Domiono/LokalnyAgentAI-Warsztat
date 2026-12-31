import unittest,tempfile
from unittest.mock import patch
from research_passages_fixture069 import *
import web_search
class Passages(unittest.TestCase):
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=read) as r:
    state.action("chat_send",{"text":Q});result=state.action("chat_send",{"text":FOLLOW})
    self.assertIn(EXPECTED,result["answer"]);self.assertIn(BODY[0][0],result["answer"]);self.assertIn(BODY[0][1],result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    self.assertIn("To nie jest pełna odpowiedź",result["answer"])
    result=state.action("chat_send",{"text":MISSING});self.assertIn("razem dopasowano 4/5",result["answer"]);self.assertNotIn("UNVERIFIED",result["answer"])
    self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,2)
   mem.db.close()
 def test_exact_four_quote_budget(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  pairs=["eksport svg","licencja mit","animacje szkieletowe","tekstury pbr"]
  decoy="Silnik Delta dokumentacja zawiera eksport licencja animacje tekstury w fikcyjnym indeksie."
  rows=["Silnik Delta dokumentacja opisuje "+p+" w fikcyjnym przykładzie." for p in pairs]
  def body(u):
   if u!=URLS[0]:return read(u)
   return public_web.extract(("<title>Synthetic QA</title>"+''.join("<p>"+x+"</p>" for x in [decoy]+rows)).encode(),u)
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,"search",side_effect=search) as s,patch.object(public_web,"read_url",side_effect=body) as r:
    state.action("chat_send",{"text":Q});result=state.action("chat_send",{"text":"Wedlug tych zrodel "+" ".join(pairs)})
    self.assertIn("razem dopasowano 8/8",result["answer"])
    self.assertTrue(all(v in result["answer"] for v in rows))
    self.assertNotIn(decoy,result["answer"]);self.assertEqual(result["answer"].count("[S1]"),4)
    self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,2)
   mem.db.close()
