import base64,tempfile,unittest
from pathlib import Path
from glb_color_fixture060 import FILES
import glb_scene060
from glb_preview060 import raster,request
from glb_basecolor060 import BAD,wrap
from png_alpha056 import decode
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestGLBColor(unittest.TestCase):
 def collect(self,b):
    t=[];s=[];glb_scene060.inspect(lambda o,n:b[o:o+n],len(b),t,s);return t,s
 def test_pixels(self):
    t,s=self.collect(FILES["colors.glb"])
    self.assertEqual(len(t),4);b=raster(t,"front",s)
    w,h,ch,pix,_,_=decode(b)
    def pixel(x,y):return tuple(pix[(y*w+x)*ch:(y*w+x)*ch+3])
    r,g,blue,yellow,cyan=[pixel(x,y) for x,y in ((45,90),(115,90),(45,160),(115,160),(200,95))]
    self.assertTrue(r[0]>180 and r[1:]==(0,0));self.assertTrue(g[1]>180 and g[0]==g[2]==0)
    self.assertTrue(blue[2]>180 and blue[:2]==(0,0));self.assertTrue(yellow[0]>180 and yellow[1]>180 and yellow[2]==0)
    self.assertTrue(cyan[2]>cyan[1]>cyan[0]>0);self.assertNotEqual(b,raster(t,"front"))
    self.assertEqual(wrap(-.25,10497),.75);self.assertEqual(wrap(-.25,33648),.25);self.assertEqual(wrap(1.5,33071),1)
 def test_unsupported(self):
    for k in ("alpha.glb","external.glb"):
        with self.assertRaises((ValueError,TypeError,KeyError)):self.collect(FILES[k])
    self.assertEqual(request("Pokaż teksturowany podgląd GLB z pliku colors.glb z przodu"),("colors.glb","front",True))
 def test_chat(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for k,b in FILES.items():(d/k).write_bytes(b)
        state=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close)
        r=state.chat.send("Pokaż kolorowy podgląd GLB z pliku colors.glb z przodu")
        self.assertIn("4 trójkątów",r["answer"]);self.assertIn("Kolor z baseColorFactor",r["answer"])
        self.assertIn("bez pełnego PBR",r["answer"]);self.assertTrue(base64.b64decode(r["photo_image"]).startswith(b"\x89PNG"))
        for k in ("alpha.glb","external.glb"):
            r=state.chat.send("Pokaż kolorowy podgląd GLB z pliku "+k);self.assertEqual(r["answer"],BAD);self.assertNotIn("photo_image",r)
        self.assertEqual({k:(d/k).read_bytes() for k in FILES},FILES)
