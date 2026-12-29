import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from source_evidence050 import summary,requested
class SourceEvidence(unittest.TestCase):
 def test_bounded_and_secret_scrub_without_model(self):
  raw="old\n"+"\n".join("password = secret-value"+str(i) for i in range(10))
  s=summary("demo.txt",raw,"new\n",False)
  self.assertNotIn("secret-value",s);self.assertIn("ukryto wiersz",s);self.assertIn("dalsze",s)
  self.assertTrue(requested("Pokaż ostatnią poprawkę"));self.assertFalse(requested("Napisz artykuł pokaż ostatnią poprawkę"))
 def test_pending_saved_reopen_and_external(self):
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);project=base/"source";project.mkdir();p=project/"demo.txt";p.write_text("unchanged\nold\n")
   db=base/"private.sqlite";m=Memory(db);s=State(Workspace(project),m,PhotoOnlyModel());key=s.w.propose("demo.txt","unchanged\nnew\n")["proposal"]
   r=s.action("chat_send",{"text":"Pokaż ostatnią poprawkę"});self.assertIn("Propozycja czeka",r["answer"]);self.assertIn("− 2: old",r["answer"]);self.assertIn("+ 2: new",r["answer"]);self.assertEqual(p.read_text(),"unchanged\nold\n")
   self.assertNotIn("− 2: old",str(s.chat.history(context_only=True)))
   s.action("apply",{"id":key});m.db.close()
   m=Memory(db);s=State(Workspace(project),m,PhotoOnlyModel())
   r=s.action("chat_send",{"text":"Pokaż ostatnią poprawkę"});self.assertIn("Zapis potwierdzony",r["answer"]);self.assertIn("+ 2: new",r["answer"])
   p.write_text("outside");r=s.action("chat_send",{"text":"Pokaż ostatnią poprawkę"});self.assertIn("Nie mogę potwierdzić",r["answer"]);self.assertNotIn("+ 2: new",r["answer"]);self.assertEqual(p.read_text(),"outside");m.db.close()
