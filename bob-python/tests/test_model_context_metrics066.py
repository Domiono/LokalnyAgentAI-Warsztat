import tempfile,unittest,hashlib
from pathlib import Path
import gui
from agent import Workspace,Memory
from model_context_metrics066 import MISSING
from model_context_metrics_fixture066 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("model called")
class ModelContext(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_generated_archive_context_chain_and_replacement(self):
  self.assertIn("192 trójkątów",self.send(Q))
  raw=self.state.chat.db.execute("SELECT archive FROM chat_media").fetchone()[0];verify(raw)
  for q,wanted in QUESTIONS:
   with self.subTest(q=q):
    self.assertIn(wanted,self.send(q))
    a=self.state.chat.last_anchor();self.assertEqual(a["sha"],hashlib.sha256(raw).hexdigest())
  self.assertIn("192 trójkątów",self.send(SECOND))
  self.assertIn("125.00 × 10.00 × 85.00 cm",self.send("Jakie ma wymiary?"))
  self.assertNotEqual(self.state.chat.last_anchor()["sha"],hashlib.sha256(raw).hexdigest())
  self.send("Oblicz 1+1")
  self.assertEqual(MISSING,self.send("Ile trójkątów ma ten model?"))
  self.assertEqual(list(self.root.iterdir()),[])
 def test_corrupt_archive_never_reused(self):
  self.send(Q);self.send(QUESTIONS[0][0])
  a=self.state.chat.last_anchor()
  self.state.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(b"forged",a["source"]))
  self.assertEqual(MISSING,self.send(QUESTIONS[1][0]))
