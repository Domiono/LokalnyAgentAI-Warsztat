from pathlib import Path
import tempfile,unittest,os,json
from unittest.mock import patch
from agent import Workspace,Memory,LocalModel
from gui import State
from functional_model_fixture067 import *
import functional_model067 as m
class FunctionalBenchmark(unittest.TestCase):
 def setUp(self):
  td=tempfile.TemporaryDirectory();self.addCleanup(td.cleanup);self.p=Path(td.name)
  h=patch.object(Path,"home",return_value=self.p);h.start();self.addCleanup(h.stop)
  self.w=Workspace(td.name);self.db=Memory(":memory:");self.addCleanup(self.db.db.close)
 def test_actual_synthetic_local_transport_and_atomic_records(self):
  with fixture() as (seen,errors),patch.dict(os.environ,{"LOCAL_AGENT_API_KEY":KEY,"LOCAL_AGENT_MODEL_MODE":""}):
   s=State(self.w,self.db,LocalModel(PORT));send=lambda q:s.chat.send(q)["answer"]
   self.assertIn("Nie ma ukończonego",send(SHOW))
   a=send(RUN);self.assertIn("poprawne 5/12, błędne 4, format 3",a);self.assertIn("6/20 sprawdzeń",a)
   self.assertIn("poprawne 12/12",send(RUN))
   old=s.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(m.KEY,)).fetchone()[0]
   self.assertEqual(send(RUN),m.BAD);self.assertEqual(s.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(m.KEY,)).fetchone()[0],old)
   self.assertNotIn("fikcyjnej",old);s=State(self.w,self.db,object())
   text=send(SHOW);self.assertIn("poprawne 12/12",text);self.assertIn("poprawne 5/12",text)
   self.assertEqual(len(seen),26);self.assertFalse(errors)
 def test_semantic_probe_and_context_forms(self):
  def grade(i,t):return m.grade(m.CASES[i],{"choices":[{"message":{"content":t}}]})
  for i,t in enumerate(GOOD):self.assertEqual(grade(i,t)[0],"ok")
  self.assertEqual(grade(1,"x"),["wrong",1])
  self.assertEqual(grade(0,"__import__('os')"),["format",0])
  self.assertEqual(grade(4,"12"),["wrong",0])
  self.assertEqual(grade(5,"W lodówce."),["format",0])
  self.assertEqual(grade(8,'{"value":4,"value":9,"source":"S1"}'),["format",0])
  self.assertEqual(grade(10,'{"value":99,"source":"S1"}'),["wrong",0])
 def test_no_model_start_or_invalid_partial_record(self):
  s=State(self.w,self.db,object());self.assertEqual(s.chat.send(RUN)["answer"],m.NO_MODEL)
  self.assertFalse(self.w.pending)
  with self.assertRaises((ValueError,TypeError)):m.load('[["invalid",[],0]]')
  with self.assertRaises(ValueError):m.local_sender("https://example.org/v1/chat/completions",None)
