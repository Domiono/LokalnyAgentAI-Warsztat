import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,startup_impact063 as impact,project_checkpoint062 as cp
from startup_impact_fixture063 import BEFORE,AFTER,EXPECTED,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Impact(unittest.TestCase):
 def test_policy(self):
  key="a"*64;old={"a.gd":"1"*64,"b.gd":"2"*64}
  raw,_=cp.apply("{}",key,"save",old)
  msg=impact.report(raw,key,{"a.gd":"3"*64},{"present":[],"missing":[],"partial":True})
  self.assertIn("pozostałe niepotwierdzone 2",msg)
  self.assertEqual(impact.report(raw,"b"*64,{},{}),cp.MISSING)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in BEFORE.items():(d/k).write_bytes(v)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    def chat(t):return s.action("chat_send",{"text":t})["answer"]
    self.assertIn("Nie ma punktu",chat("Sprawdź wpływ zmian kodu na start Godot"))
    self.assertIn("4 plików kodu",chat("Zapisz punkt kontrolny kodu projektu"))
    (d/'missing_base.gd').unlink()
    for k,v in AFTER.items():(d/k).write_bytes(v)
    for i in range(2):
     msg=chat("Które zmiany kodu wpływają na start Godot")
     self.assertIn(EXPECTED,msg)
     self.assertIn("Sprawdź po zmianie: child.gd, new.gd",msg)
     self.assertIn("Przywróć lub popraw odwołanie: missing_base.gd",msg)
     self.assertIn("Niepotwierdzony wpływ: unrelated.py",msg)
    verify(m.db.execute("SELECT value FROM chat_options WHERE name='project_checkpoint062'").fetchone()[0])
    for k,v in AFTER.items():self.assertEqual((d/k).read_bytes(),v)
   finally:m.db.close()
