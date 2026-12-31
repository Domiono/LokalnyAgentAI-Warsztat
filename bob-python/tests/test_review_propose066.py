import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,review_propose066 as r
from agent import Workspace,Memory
from review_propose_fixture066 import FILES,CASES,HOLDS
class NoModel:
 def complete(self,*arg):raise AssertionError("model called")
class ReviewProposal(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_proposal_same_snapshot_and_no_writes(self):
  for q,path,wanted,next in CASES:
   with self.subTest(q=q):
    answer=self.send(q);self.assertIn(wanted,answer);self.assertIn("Diagnoza lokalna",answer)
    pending=list(self.state.w.pending.values());self.assertEqual(len(pending),1)
    self.assertEqual(pending[0]["path"],path);self.assertEqual(pending[0]["text"].encode(),next)
    self.assertIn("exact_old",pending[0])
    self.assertIn("Odrzuciłem",self.send("Odrzuć poprawkę"))
  self.assertEqual({p.name:p.read_bytes() for p in self.root.iterdir()},FILES)
 def test_held_or_pending(self):
  for q,wanted in HOLDS[:2]:self.assertIn(wanted,self.send(q));self.assertFalse(self.state.w.pending)
  with patch.object(r,"read_bytes",side_effect=AssertionError("premature read")):
   for q,wanted in HOLDS[2:]:self.assertIn(wanted,self.send(q));self.assertFalse(self.state.w.pending)
  self.send(CASES[0][0])
  with patch.object(r,"read_bytes",side_effect=AssertionError("premature read")):
   self.assertEqual(self.send(CASES[1][0]),r.PENDING)
  self.assertEqual(len(self.state.w.pending),1)
 def test_stale_exact_bytes(self):
  self.send(CASES[0][0]);key=next(iter(self.state.w.pending))
  (self.root/"Broken.json").write_bytes(b'{"n":1,}\n')
  with self.assertRaises(ValueError):self.state.w.apply(key)
  self.assertEqual((self.root/"Broken.json").read_bytes(),b'{"n":1,}\n')
