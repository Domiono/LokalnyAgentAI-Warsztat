from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import tool_selfcheck065 as s

class Selfcheck(unittest.TestCase):
    def test_actual_synthetic_implementations(self):
        for label,check in s.CHECKS:
            with self.subTest(label):check()
        r=s.run()
        self.assertIn("6/6 obszarów",r)
        self.assertEqual(r.count("\nOK:"),6)
        self.assertIn("nie test modelu, internetu ani całego projektu",r)
    def test_identifies_actual_failing_module(self):
        with patch("units058.run",return_value="broken regression"),patch("sketch_glb060.build",return_value=b"damaged"):
            r=s.run()
        self.assertIn("4/6 obszarów",r)
        self.assertIn("BŁĄD: Kalendarz i jednostki",r)
        self.assertIn("BŁĄD: Tworzenie i odczyt geometrii GLB",r)
        self.assertNotIn("broken regression",r)
        self.assertEqual(r.count("\nOK:"),4)
    def test_no_project_or_model_access(self):
        from agent import Memory,Workspace
        from gui import State
        with tempfile.TemporaryDirectory() as td,patch.object(Path,"home",return_value=Path(td)):
            p=Path(td)/"test.py";p.write_bytes(b"synthetic project file")
            work=Workspace(td);db=Memory(":memory:")
            self.addCleanup(db.db.close)
            state=State(work,db,object())
            with patch.object(work,"path",side_effect=AssertionError("unexpected project read")):
                answer=state.chat.send("Sprawdz czy twoje narzedzia dzialaja")["answer"]
            self.assertIn("6/6 obszarów",answer)
            self.assertFalse(work.pending);self.assertFalse(work.groups)
            self.assertEqual(p.read_bytes(),b"synthetic project file")
    def test_neutral_route(self):
        for msg in ("Co potrafisz", "Nie sprawdzaj swoich narzedzi", "Sprawdz ten projekt"):
            self.assertFalse(s.request(msg))
