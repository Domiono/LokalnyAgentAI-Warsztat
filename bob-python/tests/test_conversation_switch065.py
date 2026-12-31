import tempfile,unittest
from pathlib import Path
import gui
from agent import Workspace,Memory
import conversation_switch065 as a
from local_app_revision_fixture064 import Q,CALC,CE
class NoModel:
    def complete(self,*arg):raise AssertionError("no model needed")
class ConversationContext(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_interleaved_programs_and_referral(self):
        self.send(CALC);original=(self.root/"koszt.html").read_bytes()
        self.send(Q);self.assertIn("Wybierz",self.send("Wróć do programu"))
        self.assertIn("koszt.html",self.send("Do czego możemy wrócić?"))
        self.assertIn("Wróciłem do programu koszt.html",self.send("Wróć do programu koszt.html"))
        self.assertEqual(self.state.chat.last_anchor()["name"],"koszt.html")
        self.assertIn("koszt-v2.html",self.send(CE));self.assertEqual((self.root/"koszt.html").read_bytes(),original)
        self.assertIn("Wróciłem do programu fakt.html",self.send("Wróć do ostatniego formularza"))
    def test_tamper_no_fallback(self):
        self.send(CALC);self.send(Q);(self.root/"fakt.html").write_bytes(b"edited")
        self.assertEqual(self.send("Wróć do ostatniego programu"),a.STALE)
        self.assertIsNone(self.state.chat.last_anchor())
        self.assertEqual((self.root/"fakt.html").read_bytes(),b"edited")
    def test_reset_boundary(self):
        self.send(CALC);self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(self.send("Wróć do ostatniego programu"),a.MISSING)
    def test_writing_exact_and_not_execution(self):
        draft="Cześć. Gdy wrócę, będę gotów."
        self.state.chat.add("user","Napisz zdanie.")
        self.state.chat.result(draft,anchor={"kind":"writing"})
        self.send(Q)
        self.assertEqual(self.send("Wróć do ostatniego tekstu"),draft)
        self.assertEqual(self.state.chat.last_anchor(),{"kind":"writing"})
    def test_command_bounds(self):
        for text in ("Wróć do programu ../../x.html","Wróć do programu foo.py","Wróć do ostatniego programu x.html"):
            self.assertEqual(self.send(text),a.HELP)
        self.assertIsNone(a.request("Co znaczy wróć do programu?"))
    def test_project_and_case_boundaries(self):
        rows=[("x",{"kind":"local_app064","project":"abc","app":"calculator","name":"a.html"}),("y",{"kind":"local_app064","project":"other","app":"calculator","name":"a.html"})]
        self.assertEqual(a.select(rows,"def",("latest",None,None))[0],a.MISSING)
        self.assertEqual(a.select(rows,"abc",("select",None,"a.html"))[1],rows[0][1])
        rows.append(("z",{"kind":"local_app064","project":"abc","app":"calculator","name":"A.html"}))
        self.assertEqual(a.select(rows,"abc",("select",None,"a.html"))[0],a.MISSING)
