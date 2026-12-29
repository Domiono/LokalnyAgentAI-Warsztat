import unittest,tempfile
from pathlib import Path
import gui,standalone_tools052 as s
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Todo(unittest.TestCase):
 def test_create_only(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);m=Memory(":memory:");state=gui.State(Workspace(root),m,NoModel())
   path=root/"todo.html";result=state.action("chat_send",{"text":"Utwórz prostą listę zadań HTML w pliku todo.html"});self.assertFalse(path.exists());self.assertEqual(len(result["proposals"]),1)
   state.action("apply",{"id":result["proposals"][0]["id"]});raw=path.read_bytes();self.assertEqual(raw,s.TEMPLATES["todo"].encode())
   result=state.action("chat_send",{"text":"Utwórz prostą listę zadań HTML w pliku todo.html"});self.assertIn("już istnieje",result["answer"]);self.assertEqual(path.read_bytes(),raw)
   self.assertIsNone(s.requested("Utwórz listę zadań HTML w pliku ../todo.html"));m.db.close()
if __name__=="__main__":unittest.main()
