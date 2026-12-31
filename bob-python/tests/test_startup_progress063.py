import unittest,tempfile,json
from pathlib import Path
from agent import Workspace,Memory
import gui,startup_progress063 as progress,project_tasks062 as tasks
from startup_progress_fixture063 import FILES,AFTER,verify
class NoModel:
 def complete(self,*a):raise AssertionError
class Progress(unittest.TestCase):
 def test_policy(self):
  key="a"*64;raw="{}"
  for label in (progress.PLAIN+"a.tres",progress.UID+"b.gd",progress.PLAIN+"c.gd","Inne zadanie"):
   raw,_=tasks.apply(raw,key,"add",label)
  detail={"present":["a.tres","b.gd"],"missing":[("c.gd",False)],"partial":True}
  result,msg=progress.prepare(raw,key,detail,"review")
  self.assertIsNone(result);self.assertIn("obecne 1, nadal brak 1, niepotwierdzone 1; nowe oznaczenia 0",msg)
  result,msg=progress.prepare(raw,key,detail,"mark")
  self.assertIn("nowe oznaczenia 1",msg);self.assertEqual([x[2] for x in json.loads(result)[key]["rows"]],[True,False,False,False])
  self.assertIsNone(progress.prepare(result,key,detail,"mark")[0])
  self.assertNotIn("a.tres",progress.prepare(raw,"b"*64,detail,"review")[1])
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():(d/k).write_bytes(v)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    def chat(t):return s.action("chat_send",{"text":t})["answer"]
    self.assertIn("dodane zadania 3",chat("Zaplanuj naprawę startu Godot"))
    for k,v in AFTER.items():(d/k).write_bytes(v)
    self.assertIn("obecne 1, nadal brak 1, niepotwierdzone 1; nowe oznaczenia 0",chat("Sprawdź postęp naprawy startu Godot"))
    self.assertIn("3 otwarte",chat("Pokaż zadania projektu"))
    answer=chat("Oznacz przywrócone zasoby startowe Godot")
    self.assertIn("nowe oznaczenia 1",answer);self.assertIn("lost.tres: niepotwierdzony",answer)
    self.assertIn("nowe oznaczenia 0",chat("Oznacz przywrócone zasoby startowe Godot"))
    verify(m.db.execute("SELECT value FROM chat_options WHERE name='project_tasks062'").fetchone()[0])
    for k,v in AFTER.items():self.assertEqual((d/k).read_bytes(),v)
   finally:m.db.close()
