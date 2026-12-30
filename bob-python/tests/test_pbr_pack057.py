import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
import gui,pbr_pack057 as t
from png_alpha056 import decode
from pack_fixture057 import FILES
from normal_fixture057 import NORMAL
class NoModel:
 def complete(self,*a):raise AssertionError
class Pack(unittest.TestCase):
 def test_mapping(self):
  raw=[FILES[k] for k in ('ao.png','rough.png','metal.png')]
  out,w,h=t.pack(raw);p=decode(out)
  self.assertEqual(p[:3],(8,8,3))
  self.assertEqual(p[3],bytes(c for y in range(8) for x in range(8) for c in (20+x,90+y,(x*17+y*3)%256)))
  with self.assertRaises(ValueError):t.pack(raw[:2]+[FILES['bad.png']])
  with self.assertRaises(ValueError):t.pack(raw[:2]+[NORMAL])
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Spakuj mapy PBR AO ao.png roughness rough.png metallic metal.png'})
   self.assertIn('R = AO, G = roughness, B = metallic',r['answer']);self.assertEqual(decode(base64.b64decode(r['photo_image']))[:3],(8,8,3))
   self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
