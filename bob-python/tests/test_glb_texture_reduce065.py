import base64,io,json,tempfile,unittest,zipfile
from pathlib import Path
import glb_texture_reduce065 as g
from glb_texture_reduce_fixture065 import Q,BAD,fixtures,verify,png
from png_alpha056 import decode
from agent import Memory,Workspace
import gui
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestGlbTextureReduce(unittest.TestCase):
 def test_ui_entrypoint_actual_pixels(self):
  with tempfile.TemporaryDirectory() as d:
   f=fixtures()
   for n,b in f.items():(Path(d)/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   r=s.action("chat_send",{"text":Q});self.assertIn("Zmniejszyłem 3 osadzonych map PNG",r["answer"]);verify(base64.b64decode(r["model_archive"]),f["prop.glb"])
   self.assertEqual({p.name:p.read_bytes() for p in Path(d).iterdir()},f)
   r=s.action("chat_send",{"text":BAD});self.assertEqual(r["answer"],g.BAD);self.assertNotIn("model_archive",r)
   r=s.action("chat_send",{"text":Q.replace("16 px","64 px")});self.assertIn("Żadna obsługiwana",r["answer"]);self.assertNotIn("model_archive",r)
   mem.db.close()
 def test_alpha_premult_and_valid_rgba(self):
  raw=png(2,2,bytes([255,0,0,255,0,255,0,0,0,255,0,0,255,0,0,255]),4)
  a,b,c,pix,_,_=decode(raw);self.assertEqual((a,b,c),(2,2,4))
  w,h,p=g.half(a,b,c,pix,"srgb");self.assertEqual((w,h,p),(1,1,bytes([255,0,0,128])))
  out,old,new=g.reduce_image(raw,1,"srgb");self.assertEqual(decode(out)[3],p)
  with self.assertRaises(ValueError):g.reduce_image(raw,1,"normal")
if __name__=="__main__":unittest.main()
