import tempfile,unittest
from pathlib import Path
import gui
from agent import Workspace,Memory
import result_scope065 as a
from local_app_revision_fixture064 import CALC
from absolute_model_fixture064 import Q
class NoModel:
    def complete(self,*arg):raise AssertionError
class ResultScope(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
        from creative_recipe import CreativeJobs
        self.state.creative=CreativeJobs(self.root/"creative")
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_program_real_bytes_and_tamper(self):
        self.send(CALC)
        self.assertEqual(self.send("Czy to sprawdziłeś?"),a.APP_OK)
        self.assertEqual(self.state.chat.last_anchor()["name"],"koszt.html")
        (self.root/"koszt.html").write_bytes(b"edited")
        self.assertEqual(self.send("Czy to sprawdziłeś?"),a.APP_BAD)
        self.assertIsNone(self.state.chat.last_anchor())
    def test_model_actual_archive_and_recipe(self):
        self.send(Q)
        r=self.send("Co dokładnie sprawdziłeś?")
        self.assertIn("36 trójkątów",r);self.assertIn("Nie potwierdzam fotorealizmu",r)
    def test_no_anchor_and_read_tag(self):
        self.assertEqual(self.send("Czy to jest sprawdzone?"),a.UNKNOWN)
        (self.root/"a.csv").write_bytes(b"a,b\n1,2")
        self.send("Sprawdź strukturę CSV w pliku a.csv")
        self.assertIn("Sam znacznik nie dowodzi sukcesu",self.send("Pokaż zakres potwierdzenia"))
    def test_patch_pending_without_write(self):
        path=self.root/"math.py";path.write_text("def f(x):\n    return x-1\n",encoding="utf-8")
        old=path.read_bytes();p=self.state.chat.s.w.propose("math.py","def f(x):\n    return x+1\n")
        anchor=self.state.chat.diagnosis_anchor({"proposal":p["proposal"]})
        self.state.chat.result("Wersja robocza",anchor=anchor)
        self.assertIn("czeka na zapis",self.send("Czy to sprawdziłeś?"))
        self.assertEqual(path.read_bytes(),old);self.assertEqual(self.state.chat.last_anchor()["proposal"],p["proposal"])
    def test_research_does_not_read_network(self):
        from unittest.mock import patch
        url="https://example.com/doc"
        self.state.chat.result("Research",anchor={"kind":"research","sources":[url],"read_sources":[{"kind":"web","url":url,"excerpts":["dowód"]}]})
        with patch("public_web.read_url",side_effect=AssertionError):
            self.assertIn("fragmenty 1 odczytanych",self.send("Pokaż zakres potwierdzenia"))
