import tempfile,unittest
from pathlib import Path
from material_jobs import png
from image_palette055 import request,run,palette
from agent import Workspace
class ImagePalette(unittest.TestCase):
 def test_colors(self):
  self.assertEqual(request("Pokaż dominujące kolory obrazu w pliku a.png"),"a.png")
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.png';png(p,16,16,bytes([255,0,0]*8+[0,0,255]*8)*16,3);raw=p.read_bytes()
   text=run(Workspace(d),'a.png');self.assertIn('#0000FF — 50,0%',text);self.assertIn('#FF0000 — 50,0%',text)
   self.assertEqual(p.read_bytes(),raw)
   with self.assertRaises(ValueError):palette(raw[:-1])
