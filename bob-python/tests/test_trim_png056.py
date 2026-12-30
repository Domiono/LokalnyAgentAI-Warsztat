import unittest,tempfile
from pathlib import Path
import gui,trim_png056 as t
from png_alpha056 import decode
from alpha_fixture056 import ALPHA
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Trim(unittest.TestCase):
 def test_crop_and_hold(self):
  out,w,h,tw,th,x,y=t.crop(ALPHA);self.assertEqual((w,h,tw,th,x,y),(8,8,5,6,1,1))
  original=decode(ALPHA)[3];expected=b''.join(original[(yy*8+1)*4:(yy*8+6)*4] for yy in range(1,7))
  self.assertEqual(decode(out)[3],expected)
  with self.assertRaises(ValueError):t.crop(out)
  with self.assertRaises(ValueError):t.crop(ALPHA[:-12])
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'alpha.png').write_bytes(ALPHA);m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Przytnij przezroczyste marginesy w pliku alpha.png'})
   self.assertIn('8 × 8 → 5 × 6',r['answer']);self.assertIn('photo_image',r);self.assertEqual((root/'alpha.png').read_bytes(),ALPHA);m.db.close()
