import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,normal_height058 as n
from png_alpha056 import decode
from normal_height_fixture058 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Height(unittest.TestCase):
 def test_pixels(self):
  out,w,h=n.convert(FILES['height.png'],3,False);a,b,c,pix,*_=decode(out);self.assertEqual((a,b,c),(3,3,3));self.assertEqual(pix[4*3+1],128);self.assertLess(pix[4*3],128);self.assertGreater(pix[4*3+2],128)
  out,*_=n.convert(FILES['tile.png'],3,True);w,h,c,p,*_=decode(out);self.assertEqual(p[:w*3],p[-w*3:]);self.assertTrue(all(p[y*w*3:y*w*3+3]==p[(y+1)*w*3-3:(y+1)*w*3] for y in range(h)))
  for path,tile in [('height.png',True),('color.png',False)]:
   with self.assertRaises(ValueError):n.convert(FILES[path],3,tile)
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,b in FILES.items():(root/name).write_bytes(b)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());r=s.action('chat_send',{'text':'Utwórz mapę normalną z mapy wysokości height.png jako normal.png siła 3'})['answer'];self.assertIn('OpenGL +Y',r);self.assertTrue((root/'normal.png').exists());self.assertIn('Nie nadpisałem',s.action('chat_send',{'text':'Utwórz mapę normalną z mapy wysokości height.png jako existing.png siła 3'})['answer']);self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Utwórz mapę normalną z mapy wysokości height.png jako held.png siła 3 bezszwowa'})['answer']);self.assertFalse((root/'held.png').exists());self.assertEqual(FILES,{k:(root/k).read_bytes() for k in FILES});m.db.close()
