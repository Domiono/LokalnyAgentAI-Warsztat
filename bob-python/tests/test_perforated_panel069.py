import os,base64,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,perforated_panel069 as m
from perforated_panel_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class PerforatedPanel(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   try:
    for case,q,success in CASES:
     r=s.action("chat_send",{"text":q})
     if success:
      self.assertIn("Utworzyłem płytę perforowaną",r["answer"]);blob=base64.b64decode(r["model_archive"]);verify(blob,case)
      if os.getenv("PANEL_EVAL"):
       d=Path(os.environ["PANEL_EVAL"]);d.mkdir(exist_ok=True);(d/(case+".zip")).write_bytes(blob)
     else:self.assertEqual(r["answer"],m.BAD);self.assertNotIn("model_archive",r)
   finally:mem.db.close()
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("PerforatedPanel069.request(text)"),1);self.assertEqual(j.count("PerforatedPanel069.build(getCacheDir(),perforatedPanel)"),1);self.assertLess(j.index("PerforatedPanel069.request(text)"),j.index("HollowLoft069.request(text)"))
if __name__=="__main__":unittest.main()
