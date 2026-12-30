import tempfile,unittest
from pathlib import Path
from material_jobs import png
from resize_png055 import request,run,resize
from image_palette055 import decode_opaque
from agent import Workspace
class Resize(unittest.TestCase):
 def test_box_copy(self):
  self.assertEqual(request("Zmniejsz obraz w pliku test.png do 32 px"),("test.png",32))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'test.png';png(p,64,32,bytes([255,0,0]*32+[0,0,255]*32)*32,3);raw=p.read_bytes()
   data,w,h,tw,th=run(Workspace(d),'test.png',32)
   self.assertEqual((w,h,tw,th),(64,32,32,16))
   _,_,rgb=decode_opaque(data);self.assertEqual(rgb,bytes([255,0,0]*16+[0,0,255]*16)*16)
   self.assertEqual(p.read_bytes(),raw)
   with self.assertRaises(ValueError):resize(raw,64)
   with self.assertRaises(ValueError):resize(raw,16)
