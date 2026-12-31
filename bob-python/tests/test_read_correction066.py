import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,read_correction066 as c,artifact_intent065 as a,readonly_follow065 as f
from agent import Workspace,Memory
from read_correction_fixture066 import FILES,QUESTIONS,HOLDS
class NoModel:
 def complete(self,*arg):raise AssertionError("model called")
class Correct(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_natural_correction_actual_read_and_no_writes(self):
  # Baseline narrow classifiers cannot resolve these natural corrections.
  for q,_ in QUESTIONS[1:4]:
   self.assertIsNone(a.request(q));self.assertIsNone(f.request(q))
  for q,wanted in QUESTIONS:
   with self.subTest(q=q):self.assertIn(wanted,self.send(q))
  with patch.object(a.glb_summary053,"run",side_effect=AssertionError("premature read")),patch.object(a.file_hash055,"run",side_effect=AssertionError("premature read")):
   for q,wanted in HOLDS:
    with self.subTest(q=q):self.assertIn(wanted,self.send(q))
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},FILES)
  self.assertFalse(self.state.w.pending);self.assertFalse(self.state.w.groups)
 def test_ambiguous_revision_preserves_actual_context(self):
  self.send(QUESTIONS[4][0]);self.send("Nie o to chodziło")
  self.send(HOLDS[0][0]);self.assertIn("potwierdzone wymiary",self.send("Chodziło mi o wymiary"))
  self.assertEqual(self.state.chat.last_anchor()["kind"],"read_correction066")
 def test_context_reset_does_not_restore_old_intent(self):
  self.send(QUESTIONS[0][0]);self.send(QUESTIONS[1][0])
  self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id)-2 FROM chat_messages)")
  with patch.object(f.csv_stats054,"run",side_effect=AssertionError("stale read")):
   self.assertEqual(c.MISSING,self.send(QUESTIONS[2][0]))
