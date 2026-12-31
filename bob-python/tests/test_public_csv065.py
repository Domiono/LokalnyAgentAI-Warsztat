import unittest,tempfile
from unittest.mock import patch
from public_csv_fixture065 import *
import web_table_export055,public_csv065,page_evidence
class PublicCsv(unittest.TestCase):
 def test_bounded_and_inert(self):
  p=read(URL);self.assertEqual(p["evidence"],[])
  cells=p["table_capture"]["tables"][0];self.assertEqual(cells,[["Nazwa","Ilosc","Opis"],["A","2","tekst, element"],["B","3","=1+1"]])
  out=web_table_export055.data(page_evidence.anchor(p),1);self.assertIn("'=1+1",out)
  sample,summary=public_csv065.visible("A,B\n"+"\n".join(f"{i},{i}" for i in range(10)))
  self.assertTrue(sample["limited"]);self.assertIn("ograniczona próbka",summary)
  for raw in ("A,B;C\n1,2;3","A,B\n1","A,B\n1,\"unterminated"):
   with self.assertRaises(ValueError):public_csv065.visible(raw)
 def test_actual_dispatch(self):
  from agent import Workspace,Memory
  import gui
  class NoModel:
   def complete(self,*args):raise AssertionError("Unexpected inference")
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(public_web,"read_url",side_effect=read) as r:
    result=state.action("chat_send",{"text":Q});self.assertIn(EXPECTED,result["answer"])
    result=state.action("chat_send",{"text":FOLLOW});self.assertIn("tekst, element",result["answer"]);self.assertIn("=1+1",result["answer"])
    self.assertEqual(r.call_count,1)
   mem.db.close()
