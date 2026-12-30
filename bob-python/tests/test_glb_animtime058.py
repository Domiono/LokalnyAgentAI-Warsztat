import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_animtime058 as g
from glb_animtime_fixture058 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class GLB(unittest.TestCase):
 def test_times(self):
  raw=FILES['anim.glb'];r=g.inspect(lambda o,n:raw[o:o+n],len(raw));self.assertIn('potwierdzone czasy 1, nieprawidłowe 1',r);self.assertIn('Walk QA: początek 0.000 s, koniec 1.250 s, zakres 1.250 s',r);self.assertIn('Broken QA: nieprawidłowe czasy',r);self.assertNotIn('99.000',r)
  with self.assertRaises(ValueError):g.inspect(lambda o,n:raw[o:o+n],len(raw)-1)
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,b in FILES.items():(root/name).write_bytes(b)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());r=s.action('chat_send',{'text':'Sprawdź czasy animacji GLB w pliku anim.glb'})['answer'];self.assertIn('zakres 1.250 s',r);self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Sprawdź czasy animacji GLB w pliku bad.glb'})['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
