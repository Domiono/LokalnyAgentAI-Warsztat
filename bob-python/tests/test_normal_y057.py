import unittest,tempfile,base64
from pathlib import Path
import gui,normal_y057 as t
from png_alpha056 import decode
from normal_fixture057 import NORMAL,fixture
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class Normal(unittest.TestCase):
 def test_exact(self):
  for raw in (NORMAL,fixture(3)):
   out,w,h=t.convert(raw);self.assertEqual((w,h),(8,8));src=decode(raw);dst=decode(out);ch=src[2]
   self.assertEqual(src[:3],dst[:3]);self.assertEqual(dst[3],bytes(255-v if i%ch==1 else v for i,v in enumerate(src[3])));self.assertEqual(decode(t.convert(out)[0])[3],src[3])
  with self.assertRaises(ValueError):t.convert(NORMAL[:-12])
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'normal.png').write_bytes(NORMAL);m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Odwroc kanal Y mapy normalnej w pliku normal.png'});self.assertIn('Odwróciłem kanał Y',r['answer']);self.assertEqual(decode(base64.b64decode(r['photo_image']))[3],decode(t.convert(NORMAL)[0])[3]);self.assertEqual((root/'normal.png').read_bytes(),NORMAL);m.db.close()
