import unittest,tempfile
from pathlib import Path
from copy import deepcopy
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
from sketch_parts060 import request,build,BAD,HELP
from sketch_preview059 import latest
from local_blender059 import current,revision
START="Zbuduj szkic 3D z bryły box podstawa 18x18x2 cm"
ADD="Dodaj do szkicu 3D walec slupek 3x3x25 cm na części podstawa"
TOP="Dodaj do szkicu 3D prostopadłościan uchwyt 12x5x3 cm na części slupek"
class TestParts(unittest.TestCase):
    def test_build(self):
        a=build(request(START));b=build(request(ADD),a);c=build(request(TOP),b)
        self.assertEqual(len(c["parts"]),3);self.assertEqual(a["parts"],c["parts"][:1]);self.assertEqual(b["parts"],c["parts"][:2])
        self.assertAlmostEqual(c["parts"][-1]["position"][2]+c["parts"][-1]["size"][2]/2,.3)
        self.assertEqual(c["materials"],a["materials"])
        self.assertEqual(c["parts"][-1]["name"],"uchwyt")
    def test_negative(self):
        a=build(request(START));b=build(request(ADD),a);before=deepcopy(b)
        for q in (ADD,ADD.replace("slupek","drugi"),TOP.replace("slupek","missing"),TOP.replace("12x5x3","0x5x3")):
            with self.assertRaises(ValueError):build(request(q),b)
        self.assertEqual(b,before)
        self.assertIsNone(request("Dodaj plik do GitHuba"))
        self.assertEqual(request("Dodaj do szkicu 3D coś"),("help",))
        self.assertIsNone(request("czy możesz dodać do szkicu 3D walec"))
    def test_real_chat(self):
        with tempfile.TemporaryDirectory() as t:
            s=State(Workspace(Path(t)),Memory(":memory:"),NoModel())
            self.addCleanup(s.m.db.close);s.creative.root=Path(t)/"jobs";chat=s.chat
            for q,name in [(START,"podstawa"),(ADD,"podstawa, slupek"),(TOP,"podstawa, slupek, uchwyt")]:
                r=chat.send(q);self.assertIn("Części: "+name,r["answer"])
                anchor=latest(chat.db);self.assertTrue(current(chat,anchor))
                if q==START:first=anchor
            last=latest(chat.db);self.assertEqual(current(chat,first)["recipe"]["parts"],current(chat,last)["recipe"]["parts"][:1])
            self.assertEqual(chat.send(ADD)["answer"],BAD);self.assertEqual(latest(chat.db),last)
            self.assertIn("Dodano część: uchwyt",chat.send("Co się zmieniło w szkicu 3D")["answer"])
            self.assertIn("Cofnąłem",chat.send("Cofnij zmianę szkicu 3D")["answer"])
            self.assertEqual(len(current(chat,latest(chat.db))["recipe"]["parts"]),2)
            self.assertIn("Ponowiłem",chat.send("Ponów zmianę szkicu 3D")["answer"])
            self.assertEqual(revision(latest(chat.db)),revision(last))
            self.assertEqual(chat.send("Dodaj do szkicu 3D coś")["answer"],HELP)
