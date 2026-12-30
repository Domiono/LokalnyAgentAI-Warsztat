import base64,tempfile,unittest,struct
from pathlib import Path
from glb_preview_fixture060 import FILES
import glb_scene060
from glb_preview060 import raster,request,BG,N,BAD
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestGLBPreview(unittest.TestCase):
 def collect(self,b):
    t=[];glb_scene060.inspect(lambda o,n:b[o:o+n],len(b),t);return t
 def test_geometry(self):
    t=self.collect(FILES["model.glb"])
    self.assertEqual(len(t),24);self.assertLess(max(v[0] for face in t for v in face),5)
    views={v:raster(t,v) for v in ("iso","front","side","back","top")}
    for b in views.values():self.assertEqual(struct.unpack_from(">II",b,16),(256,256));self.assertGreater(len(b),500)
    self.assertEqual(len(set(views.values())),5)
    # Occlusion must make output independent of drawing order for triangles
    # at separated depths in the same projected region.
    far=((0,0,0),(1,0,0),(0,1,0));near=((0,0,2),(1,0,3),(0,1,2))
    self.assertEqual(raster([far,near],"front"),raster([near,far],"front"))
    self.assertEqual(raster([far,near],"front"),raster([near],"front"));self.assertNotEqual(raster([far],"front"),raster([near],"front"))
 def test_hold(self):
    for k in ("skinned.glb","lines.glb"):
        with self.assertRaises((ValueError,TypeError)):self.collect(FILES[k])
    with self.assertRaises(ValueError):raster([((0,0,0),(0,0,0),(0,0,0))],"front")
    self.assertIsNone(request("Usuń model GLB z pliku model.glb"))
 def test_chat(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for k,b in FILES.items():(d/k).write_bytes(b)
        state=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close)
        answers=[]
        for extra in (""," z boku"):
            r=state.chat.send("Pokaż podgląd GLB z pliku model.glb"+extra)
            self.assertIn("24 trójkątów",r["answer"]);self.assertIn("bez tekstur, materiałów i animacji",r["answer"]);answers.append(base64.b64decode(r["photo_image"]))
        self.assertNotEqual(*answers)
        r=state.chat.send("Pokaż model GLB z pliku skinned.glb");self.assertEqual(r["answer"],BAD);self.assertNotIn("photo_image",r)
        self.assertEqual({k:(d/k).read_bytes() for k in FILES},FILES)
