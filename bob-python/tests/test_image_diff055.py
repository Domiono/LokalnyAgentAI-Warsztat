import tempfile,unittest
from pathlib import Path
from material_jobs import png
from image_diff055 import request,run,compare
from image_palette055 import decode_opaque
from agent import Workspace
class ImageDifference(unittest.TestCase):
 def test_difference(self):
  self.assertEqual(request("Porównaj obrazy a.png i b.png"),("a.png","b.png"))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.png';q=Path(d)/'b.png'
   png(p,16,16,bytes([0,0,0]*256),3);png(q,16,16,bytes([0,0,0]*8+[0,255,0]*8)*16,3)
   a,b=p.read_bytes(),q.read_bytes();data,text=run(Workspace(d),'a.png','b.png')
   self.assertIn('128/256 (50,0%)',text);self.assertIn('42,50/255',text);self.assertIn('255/255',text)
   self.assertEqual(decode_opaque(data)[2],bytes([0,0,0]*8+[255,0,0]*8)*16)
   self.assertEqual((p.read_bytes(),q.read_bytes()),(a,b))
   self.assertIn('0/256 (0,0%)',compare(a,a)[1])
