import tempfile,unittest,json
from pathlib import Path
from assetrepair_fixture061 import FILES,EXPECTED,SCRIPT
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
from learn_patch061 import BAD,SAVED,EXISTS,SOURCE
Q="Zapamiętaj ostatnią poprawkę jako doświadczenie"
class TestLearnPatch(unittest.TestCase):
 def test_policy(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():p=d/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close)
   self.assertEqual(s.chat.send(Q)["answer"],BAD)
   s.chat.send("Napraw brakujący zasób w skrypcie controller.gd");key=next(iter(s.w.pending));s.action("apply",{"id":key})
   (d/"controller.gd").write_bytes(EXPECTED+b"# changed\n")
   self.assertEqual(s.chat.send(Q)["answer"],BAD);self.assertEqual(s.m.db.execute("SELECT count(*) FROM lessons").fetchone()[0],0)
   (d/"controller.gd").write_bytes(EXPECTED)
   self.assertEqual(s.chat.send(Q)["answer"],SAVED)
   self.assertEqual(s.chat.send(Q)["answer"],EXISTS)
   rows=s.m.db.execute("SELECT task,lesson,evidence FROM lessons").fetchall();self.assertEqual(len(rows),1)
   row=rows[0];self.assertEqual(json.loads(row[2])["source"],SOURCE)
   self.assertNotIn("controller.gd"," ".join(row));self.assertNotIn("icon.png"," ".join(row))
   answer=s.chat.send("Pokaż sprawdzone rozwiązania dla Godot")["answer"];self.assertIn("Godot: brakujący zasób",answer)
   proof=s.chat.send("Pokaż dowód rozwiązania 1")["answer"];self.assertIn("Nie uruchomiono Godot",proof)
   self.assertEqual((d/"controller.gd").read_bytes(),EXPECTED)
 def test_unsupported(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"test.txt";p.write_text("before")
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close)
   k=s.w.propose("test.txt","after")["proposal"];s.w.apply(k,s.undo)
   self.assertEqual(s.chat.send(Q)["answer"],BAD)
if __name__=="__main__":unittest.main()
