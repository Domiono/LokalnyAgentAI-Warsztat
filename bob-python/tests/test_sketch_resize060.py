from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
from test_sketch_parts060 import START,ADD,TOP
from sketch_parts060 import build,request as part_request
from sketch_resize060 import request,resized,difference,BAD
from sketch_preview059 import latest
from local_blender059 import current,revision
EDIT="Zmień wymiary części uchwyt szkicu 3D na 16x5x3 cm"
class Resize(unittest.TestCase):
    def setup_recipe(self):
        a=build(part_request(START));b=build(part_request(ADD),a);return build(part_request(TOP),b)
    def test_part(self):
        a=self.setup_recipe();before=deepcopy(a)
        b=resized(a,"uchwyt",[.16,.05,.04])
        self.assertEqual(a,before);self.assertEqual(a["parts"][:2],b["parts"][:2]);self.assertEqual(a["materials"],b["materials"])
        self.assertAlmostEqual(b["parts"][2]["position"][2]-b["parts"][2]["size"][2]/2,.27)
        self.assertIn("16 × 5 × 4 cm",difference(a,b))
        modified=deepcopy(b);modified["parts"][0]["position"][0]=.01
        self.assertIsNone(difference(a,modified))
    def test_reject(self):
        a=self.setup_recipe()
        for name,size in [("slupek",[.03,.03,.20]),("brak",[.1,.1,.1]),("uchwyt",[.01,.1,.1]),("podstawa",[.2,.2,.1])]:
            with self.assertRaises(ValueError):resized(a,name,size)
        a["parts"][2]["position"][0]=.3
        with self.assertRaises(ValueError):resized(a,"uchwyt",[.16,.05,.04])
        self.assertIsNone(request("Zmień wymiary okna w kodzie"))
    def test_chat(self):
        with tempfile.TemporaryDirectory() as t:
            s=State(Workspace(Path(t)),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(t)/"jobs";chat=s.chat
            for q in (START,ADD,TOP):chat.send(q)
            old=latest(chat.db);self.assertIn("16 × 5 × 3 cm",chat.send(EDIT)["answer"])
            new=latest(chat.db);self.assertEqual(current(chat,new)["recipe"]["parts"][:2],current(chat,old)["recipe"]["parts"][:2])
            self.assertIn("Zmieniono wymiary części uchwyt",chat.send("Co się zmieniło w szkicu 3D")["answer"])
            self.assertIn("Cofnąłem",chat.send("Cofnij zmianę szkicu 3D")["answer"])
            self.assertEqual(revision(latest(chat.db)),revision(old))
            self.assertIn("Ponowiłem",chat.send("Ponów zmianę szkicu 3D")["answer"])
            self.assertEqual(revision(latest(chat.db)),revision(new))
