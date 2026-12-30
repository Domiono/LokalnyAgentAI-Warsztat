import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_transforms058 as g
from glb_transforms_fixture058 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class GLB(unittest.TestCase):
 def test_flags(self):
  raw=FILES['rig.glb'];r=g.inspect(lambda o,n:raw[o:o+n],len(raw));self.assertIn('nieprawidłowy zapis 1, zerowa skala 1, ujemna skala lub odbicie 1, niejednorodna skala 2, quaternion poza normą 1, nieortogonalna macierz 1',r);self.assertIn('Mirror: ujemna skala',r);self.assertIn('Sheared: niejednorodna skala, nieortogonalna macierz',r);self.assertEqual(g.classify({'rotation':[0,0,0,1]}),set())
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,b in FILES.items():(root/name).write_bytes(b)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());r=s.action('chat_send',{'text':'Sprawdź transformacje węzłów GLB w pliku rig.glb'})['answer'];self.assertIn('węzły sprawdzone 6 z 6',r);self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Sprawdź transformacje węzłów GLB w pliku bad.glb'})['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
