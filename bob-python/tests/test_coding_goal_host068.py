import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,coding_goal_host068 as host
from coding_goal_fixture068 import *
class Tests(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):
  self.mem.db.close();self.d.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_actual_natural_goal_no_technical_command(self):
  ans=self.send(PRICE_GOAL);self.assertIn("test_checkout.py: 1/4 zaliczone",ans);self.assertIn("po 4/4",ans)
  self.assertEqual((self.root/"checkout.py").read_bytes(),PRICE);k=next(iter(self.state.w.pending));self.assertIn("coding_workflow068",self.state.w.pending[k])
  self.assertIsNone(self.state.chat.drafts.load());self.state.action("apply",{"id":k});self.assertEqual((self.root/"checkout.py").read_bytes(),PRICE_EXPECTED)
 def test_typed_natural_goal(self):
  ans=self.send(GATE_GOAL);self.assertIn("vip_access.cases.csv: 2/4 zaliczone",ans);self.assertIn("po 4/4",ans)
  k=next(iter(self.state.w.pending));self.state.action("apply",{"id":k});self.assertEqual((self.root/"vip_access.py").read_bytes(),GATE_EXPECTED)
 def test_readonly_does_not_stage(self):
  ans=self.send(READ_GOAL);self.assertIn("Zakończyłem analizę bez przygotowania zapisu",ans);self.assertFalse(self.state.w.pending)
 def test_mixed_external_not_authorized(self):
  self.assertIsNone(host.authority("Napraw kod i wyslij na Github","programming"))
 def test_cancel_before_review_no_patch(self):
  import contextlib
  checks=iter([False,True]);window=lambda:contextlib.nullcontext(lambda:next(checks,True))
  # This is genuine host route, injected disconnect signal only.
  with patch("research_stop059.local_goal_window068",window,create=True):
   self.assertIn(host.PAUSED,self.send(PRICE_GOAL))
  self.assertFalse(self.state.w.pending);self.assertEqual((self.root/"checkout.py").read_bytes(),PRICE)
 def test_unrelated_test_file_does_not_claim_goal(self):
  self.assertIsNone(host.request(self.state.chat,"Cienie drzewa drgaja, popraw","diagnosis"))
  self.assertFalse(self.state.w.pending)
