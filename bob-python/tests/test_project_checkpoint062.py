import unittest,tempfile,json
from pathlib import Path
from agent import Workspace,Memory
import gui,project_checkpoint062 as c
class NoModel:
 def complete(self,*a):raise AssertionError
class Test(unittest.TestCase):
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);(d/"a.py").write_text("print(1)\n");(d/"b.gd").write_text("extends Node\n");(d/"c.py").write_text("print(3)\n")
   m=Memory(":memory:");s=gui.State(Workspace(d),m,NoModel())
   try:
    def send(text):return s.action("chat_send",{"text":text})["answer"]
    self.assertIn("Nie ma punktu",send("Co zmieniło się w kodzie projektu?"))
    self.assertIn("3 plików kodu",send("Zapisz punkt kontrolny kodu projektu"))
    (d/"a.py").write_text("print(2)\n");(d/"b.gd").unlink();(d/"new.py").write_text("print(4)\n")
    for x in ("dodane 1, usunięte 1, zmienione 1, bez zmian 1","Dodane: new.py","Usunięte: b.gd","Zmienione: a.py"):self.assertIn(x,send("Co zmieniło się w kodzie projektu?"))
    raw=s.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(c.KEY,)).fetchone()[0];self.assertNotIn("print",raw);self.assertEqual(len(next(iter(c.load(raw).values()))),3)
    (d/"d.py").write_text("token = 'SYNTHETIC_IGNORED_FIELD'\n")
    self.assertIn("Nie potwierdziłem punktu",send("Zapisz stan kodu projektu"));self.assertEqual(s.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(c.KEY,)).fetchone()[0],raw)
   finally:m.db.close()
 def test_scope(self):
  a="a"*64;b="b"*64;r,_=c.apply("{}",a,"save",{"a.py":"1"*64})
  self.assertEqual(c.apply(r,b,"compare",{})[1],c.MISSING)
  self.assertFalse(c.safe("../a.py"))
