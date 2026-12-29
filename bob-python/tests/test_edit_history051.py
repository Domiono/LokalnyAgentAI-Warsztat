import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from edit_history051 import EditHistory,requested
class EditHistoryTests(unittest.TestCase):
 def test_save_undo_restart_and_project_scope(self):
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);root=base/"project";root.mkdir();f=root/"script.py";f.write_text("def f():\n    return 1\n")
   db=base/"private.sqlite";m=Memory(db);s=State(Workspace(root),m,PhotoOnlyModel())
   key=s.w.propose("script.py","def f():\n    return 2\n")["proposal"];s.action("apply",{"id":key})
   r=s.action("chat_send",{"text":"Cofnij ostatnią poprawkę"});s.action("apply",{"id":r["proposals"][0]["id"]})
   m.db.close();m=Memory(db);s=State(Workspace(root),m,PhotoOnlyModel())
   r=s.action("chat_send",{"text":"Pokaż historię zmian"});self.assertIn("cofnięto: script.py",r["answer"]);self.assertIn("zapisano: script.py",r["answer"]);self.assertNotIn("return 1",r["answer"])
   other=base/"other";other.mkdir();t=State(Workspace(other),m,PhotoOnlyModel())
   r=t.action("chat_send",{"text":"Pokaż historię zmian"});self.assertIn("Nie ma zapisanej historii",r["answer"]);self.assertNotIn("script.py",r["answer"])
   k=s.w.propose("script.py","def f():\n    return 3\n")["proposal"]
   with patch("agent.os.replace",side_effect=OSError("I/O")):
    with self.assertRaises(OSError):s.action("apply",{"id":k})
   self.assertEqual(m.db.execute("SELECT COUNT(*) FROM edit_history051").fetchone()[0],2);m.db.close()
 def test_bounded_and_intent(self):
  m=Memory(":memory:");h=EditHistory(m.db)
  for i in range(35):h.record("p",f"{i}.txt","save")
  self.assertEqual(m.db.execute("SELECT COUNT(*) FROM edit_history051").fetchone()[0],30)
  self.assertNotIn(": 0.txt",h.summary("p"))
  self.assertTrue(requested("Pokaż historię zmian"));self.assertFalse(requested("Napisz artykuł pokaż historię zmian"));m.db.close()
