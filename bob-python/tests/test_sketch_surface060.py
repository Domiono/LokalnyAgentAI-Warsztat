from copy import deepcopy
from pathlib import Path
import tempfile,unittest
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
from test_sketch_parts060 import START,ADD,TOP
from sketch_parts060 import build,request as part_request
from sketch_surface060 import request,modify,difference,BAD
from sketch_preview059 import latest
from local_blender059 import current,revision
MAT="Zmień materiał części podstawa szkicu 3D na drewno"
COLOR="Zmień kolor części uchwyt szkicu 3D na #964B20"
class Surface(unittest.TestCase):
    def recipe(self):
        a=build(part_request(START));b=build(part_request(ADD),a);return build(part_request(TOP),b)
    def test_isolate(self):
        a=self.recipe();orig=deepcopy(a);b=modify(a,"podstawa","material","wood")
        self.assertEqual(a,orig);self.assertEqual(a["parts"][1:],b["parts"][1:]);self.assertEqual(a["materials"][0],b["materials"][0])
        self.assertEqual(b["materials"][1]["texture"],"wood");self.assertEqual(difference(a,b),"Zmieniono materiał części podstawa na drewno.")
        c=modify(b,"podstawa","kolor",[.2,.3,.4]);self.assertEqual(b["parts"],c["parts"]);self.assertEqual(b["materials"][0],c["materials"][0]);self.assertIsNotNone(difference(b,c))
        d=deepcopy(c);d["parts"][1]["position"][0]=.05;self.assertIsNone(difference(b,d))
    def test_negative(self):
        a=self.recipe()
        for name,kind,value in [("brak","material","wood"),("uchwyt","material","glass"),("uchwyt","material","solid")]:
            with self.assertRaises(ValueError):modify(a,name,kind,value)
        self.assertIsNone(request("Zmień materiał sceny"))
    def test_chat(self):
        with tempfile.TemporaryDirectory() as t:
            s=State(Workspace(Path(t)),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close);s.creative.root=Path(t)/"jobs";chat=s.chat
            for q in (START,ADD,TOP):chat.send(q)
            a=latest(chat.db);self.assertIn("na drewno",chat.send(MAT)["answer"]);b=latest(chat.db)
            self.assertIn("#964B20",chat.send(COLOR)["answer"]);c=latest(chat.db)
            self.assertEqual(current(chat,a)["recipe"]["parts"][1],current(chat,c)["recipe"]["parts"][1])
            self.assertIn("Cofnąłem",chat.send("Cofnij zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(chat.db)),revision(b))
            self.assertIn("Ponowiłem",chat.send("Ponów zmianę szkicu 3D")["answer"]);self.assertEqual(revision(latest(chat.db)),revision(c))
