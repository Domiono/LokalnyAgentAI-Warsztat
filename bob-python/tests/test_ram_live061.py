import os,re,tempfile,unittest,sys,subprocess
from ram_live061 import requested,working_set,handle
from gui import State,PhotoOnlyModel
from agent import Workspace,Memory
from test_photo_reopen054 import NoModel
from managed_engine import ManagedEngine
class TestRamLive(unittest.TestCase):
 def test_policy(self):
  self.assertTrue(requested("Ile RAM zużywa Bob?"));self.assertTrue(requested("Bob, ile RAM zużywasz?"));self.assertFalse(requested("Ile miejsca zajmują modele?"))
  self.assertGreater(working_set(),0)
  if os.name=="nt":
   p=subprocess.Popen([sys.executable,"-c","import time; time.sleep(20)"])
   try:
    model=object.__new__(ManagedEngine);model.proc=p
    self.assertRegex(handle(model),r"Własny proces silnika modelu .*: [1-9][0-9]*(?:\.[0-9])? MiB")
    self.assertIsNone(p.poll())
   finally:p.terminate();p.wait(timeout=10)
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as td:
   s=State(Workspace(td),Memory(":memory:"),PhotoOnlyModel());self.addCleanup(s.m.db.close)
   answer=s.chat.send("Ile RAM zużywa Bob?")["answer"]
   self.assertIn("Rzeczywisty odczyt RAM",answer)
   self.assertRegex(answer,r"Proces aplikacji Bob .*: [1-9][0-9]*(?:\.[0-9])? MiB")
   self.assertIn("nieuruchomiony",answer)
if __name__=="__main__":unittest.main()
