import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_texture058 as g
from glb_texture_fixture058 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class GLB(unittest.TestCase):
 def test_texture(self):
  raw=FILES['textures.glb'];r=g.inspect(lambda o,n:raw[o:o+n],len(raw));self.assertIn('potwierdzone unikalne nagłówki 2, powielone zakresy 1, pominięte 1',r);self.assertIn('RGBA8: razem 6160 B; z pełnymi mipmapami 8208 B',r);self.assertIn('JPEG QA: 48 × 32',r);self.assertNotIn('example.invalid',r)
  with self.assertRaises(ValueError):g.inspect(lambda o,n:raw[o:o+n],len(raw)-1)
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,b in FILES.items():(root/name).write_bytes(b)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());r=s.action('chat_send',{'text':'Sprawdź pamięć tekstur GLB w pliku textures.glb'})['answer'];self.assertIn('6160 B',r);self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Sprawdź pamięć tekstur GLB w pliku bad.glb'})['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
