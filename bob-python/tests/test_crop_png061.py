import base64,tempfile,unittest
from pathlib import Path
from crop_png061 import request,crop,BAD
from crop_fixture061 import fixture,expected
from png_alpha056 import decode
from test_photo_reopen054 import NoModel
from gui import State
from agent import Workspace,Memory
Q="Wytnij fragment z pliku atlas.png x 3 y 2 szerokość 6 wysokość 5"
class TestCrop(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(request(Q),("atlas.png",3,2,6,5))
  for ch in (3,4):
   png,*_=crop(fixture(ch),3,2,6,5);w,h,c,p,_,_=decode(png);self.assertEqual((w,h,c,p),(6,5,ch,expected(ch)))
  for rect in ((15,0,2,2),(0,0,0,1),(-1,0,3,3)):
   with self.assertRaises(ValueError):crop(fixture(),*rect)
  with self.assertRaises(ValueError):crop(fixture()[:-12],3,2,6,5)
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as td:
   path=Path(td)/"atlas.png";raw=fixture();path.write_bytes(raw)
   s=State(Workspace(td),Memory(":memory:"),NoModel());self.addCleanup(s.m.db.close)
   r=s.chat.send(Q);self.assertIn("6 × 5",r["answer"]);png=base64.b64decode(r["photo_image"]);self.assertEqual(decode(png)[3],expected());self.assertEqual(path.read_bytes(),raw)
   r=s.chat.send(Q.replace("x 3","x 15"));self.assertEqual(r["answer"],BAD);self.assertEqual(path.read_bytes(),raw)
if __name__=="__main__":unittest.main()
