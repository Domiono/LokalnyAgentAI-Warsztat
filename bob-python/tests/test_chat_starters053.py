import tempfile,unittest
from unittest.mock import patch
from pathlib import Path
import chat_starters053 as s
import gui,project_audit052,research,research_source052,capabilities
from agent import Workspace,Memory
class NoModel:
    def complete(self,*a):raise AssertionError("no inference")
class TestStarters(unittest.TestCase):
    def anchor(self,n=2):
        urls=["https://example.org/a","https://example.net/b"][:n]
        return {"kind":"research","sources":urls,"read_sources":[{"kind":"web","url":url,"excerpts":["actual text"]} for url in urls]}
    def test_context_and_existing_routes(self):
        for project in (False,True):
            for anchor in (None,self.anchor(1),self.anchor(2)):
                options=s.starters(project,anchor);messages=[x["message"] for x in options]
                self.assertLessEqual(len(options),3)
                self.assertEqual("Sprawdź składnię projektu" in messages,project)
                self.assertEqual("Pokaż odczyt źródła S2" in messages,anchor==self.anchor(2))
                self.assertEqual("Pokaż odczyt źródła S1" in messages,anchor==self.anchor(1))
                for msg in messages:
                    self.assertTrue(capabilities.kind(msg) or project_audit052.command(msg) or research_source052.request(msg) or research.query(msg))
    def test_invalid_second_not_suggested(self):
        for invalid in ("http://example.net/b",None,"https://example.net/login"):
            a=self.anchor();a["sources"][1]=invalid;a["read_sources"][1]["url"]=invalid
            self.assertEqual(s.source_index(a),1)
        a=self.anchor();a["read_sources"][1]["excerpts"]=[];self.assertEqual(s.source_index(a),1)
        a=self.anchor();a["read_sources"][0]["url"]="https://example.org/different";a["read_sources"][1]["excerpts"]=[];self.assertIsNone(s.source_index(a))
    def test_actual_state_action_is_inert(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);path=root/"main.py";path.write_text("x = 1")
            mem=Memory(":memory:");state=gui.State(Workspace(root),mem,NoModel())
            with patch("public_web.read_url",side_effect=AssertionError("network")),patch.object(state.w,"list_inventory",side_effect=AssertionError("read project contents")):
                before=state.chat.history();a=state.action("chat_starters",{})
                self.assertEqual(before,state.chat.history());self.assertEqual(path.read_text(),"x = 1")
                self.assertIn("Sprawdź składnię projektu",[x["message"] for x in a["starters"]])
            mem.db.close()
if __name__=="__main__":unittest.main()
