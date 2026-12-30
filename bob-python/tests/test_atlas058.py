import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,atlas058
from atlas_fixture058 import FILES,COLORS
from png_alpha056 import decode
class NoModel:
 def complete(self,*a):raise AssertionError
class Atlas(unittest.TestCase):
 def test_pixels(self):
  data,*sizes=atlas058.convert([FILES[n+'.png'] for n in 'abcd']);self.assertEqual(sizes,[2,2,12,12]);w,h,ch,pix,*_=decode(data);self.assertEqual((w,h,ch),(12,12,4))
  src=[decode(FILES[n+'.png'])[3] for n in 'abcd']
  for y in range(h):
   for x in range(w):
    a=src[(y//6)*2+x//6];sx=min(1,max(0,x%6-2));sy=min(1,max(0,y%6-2));j=(sy*2+sx)*4;self.assertEqual(pix[(y*w+x)*4:(y*w+x+1)*4],a[j:j+4])
  with self.assertRaises(ValueError):atlas058.convert([FILES[n+'.png'] for n in ('a','b','c','wrong')])
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());r=s.action('chat_send',{'text':'Zrób atlas tekstur a.png b.png c.png d.png jako atlas.png'})['answer'];self.assertIn('12 × 12',r);self.assertIn('x=8, y=8',r);self.assertTrue((root/'atlas.png').exists());self.assertIn('Nie nadpisałem',s.action('chat_send',{'text':'Zrób atlas a.png b.png c.png d.png jako existing.png'})['answer']);self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Zrób atlas a.png b.png c.png wrong.png jako held.png'})['answer']);self.assertFalse((root/'held.png').exists());self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
