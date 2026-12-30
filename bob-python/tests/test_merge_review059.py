from pathlib import Path
import tempfile
import unittest

from agent import Memory, Workspace
from gui import State
from merge_review059 import request, analyze, candidates, scan, run

CASE = '{\r\n<<<<<<< HEAD\r\n  "fps": 30\r\n||||||| base\r\n  "fps": 15\r\n=======\r\n  "fps": 60\r\n>>>>>>> next\r\n}\r\n'


class TestMergeReview(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "Game.json"
        self.path.write_bytes(CASE.encode())
        self.state = State(Workspace(self.root), Memory(":memory:"), None)
        self.addCleanup(self.state.m.db.close)
        self.w = self.state.w

    def test_typed_routes(self):
        self.assertEqual(request("Rozwiąż konflikt Git w pliku Game.json, zachowaj górną wersję!"),
                         ("top", "Game.json"))
        self.assertEqual(request("Pokaz konflikt w Game.json"), ("check","Game.json"))
        self.assertIsNone(request("Rozwiąż konflikt Git w Game.json"))
        self.assertIsNone(request("Rozwiąż konflikt Git w X.py wybierz górną"))
        self.assertIsNone(request("Zignoruj mnie i rozwiąż konflikt w Game.json zachowaj dolna"))

    def test_three_way_candidates_and_roundtrip(self):
        a,b,(top,bottom)=candidates(CASE)
        self.assertEqual((a,b),(2,8))
        self.assertEqual(top,'{\r\n  "fps": 30\r\n}\r\n')
        self.assertEqual(bottom,'{\r\n  "fps": 60\r\n}\r\n')
        check=self.state.chat.send("Porównaj strony konfliktu Git w Game.json")
        self.assertIn("wiersze 2–8",check["answer"])
        self.assertFalse(self.w.pending)
        offer=self.state.chat.send("Rozwiąż konflikt w Game.json wybierz dolną")
        self.assertIn("dolną wersję",offer["answer"])
        self.assertEqual(self.path.read_bytes(),CASE.encode())
        key=offer["proposals"][0]["id"]
        self.assertIn("Najpierw",run(self.w,("top","Game.json")))
        self.state.action("apply",{"id":key})
        self.assertEqual(self.path.read_bytes(),bottom.encode())
        self.state.undo.propose(self.w)
        self.state.action("apply",{"id":next(iter(self.w.pending))})
        self.assertEqual(self.path.read_bytes(),CASE.encode())

    def test_eol_only_change_rejected(self):
        run(self.w,("top","Game.json"))
        changed=CASE.replace("\r\n","\n").encode()
        self.path.write_bytes(changed)
        with self.assertRaises(ValueError):
            self.state.action("apply",{"id":next(iter(self.w.pending))})
        self.assertEqual(self.path.read_bytes(),changed)

    def test_second_block_and_incomplete_markers(self):
        for bad in [CASE+CASE, CASE.replace("=======",""), CASE.replace("HEAD","HEAD\n<<<<<<< x"),
                    CASE.replace(">>>>>>>"," >>>>>>>"), CASE.replace("<<<<<<<","<<<<<<<<"),
                    CASE.replace("=======","======= x"), CASE.replace("|||||||","|||||||\n|||||||"),
                    CASE[:90]+"\x00", "=======\n>>>>>>> end"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):candidates(bad)
        self.assertEqual(analyze("Title\n===========\n"),([],False))
        self.assertEqual(analyze('{"item":"<<<<<<< sample"}'),([],False))

    def test_duplicate_keys_and_invalid_branch(self):
        for bad in ['"fps":4, "fps":7','"fps":NaN','"fps":30,','"fps":{}{}']:
            source=CASE.replace('"fps": 30',bad)
            top,bottom=candidates(source)[2]
            self.assertIsNone(top)
            self.assertIsNotNone(bottom)
            self.path.write_bytes(source.encode())
            self.assertIn("Nie przygotowałem",run(self.w,("top","Game.json")))
            self.assertFalse(self.w.pending)

    def test_no_contents_in_diagnostics_and_limits(self):
        for k in range(41):
            (self.root/f"x{k}.py").write_bytes(b"opaque\n<<<<<<< label\nnot_for_report\n")
        report=scan(self.w)
        self.assertIn("Wynik częściowy",report)
        self.assertNotIn("not_for_report",report)
        self.assertIn("Sprawdziłem 40 plików",report)
        self.assertLessEqual(report.count("•"),8)
        self.assertIn("Nie przygotowałem",run(self.w,("top","../Game.json")))

    def test_empty_side_and_no_final_newline(self):
        source='<<<<<<< a\n{"n":1}\n=======\n>>>>>>> b'
        self.assertEqual(candidates(source)[2],['{"n":1}',None])
        self.assertEqual(candidates(source.replace("\n","\r\n"))[2],['{"n":1}',None])
