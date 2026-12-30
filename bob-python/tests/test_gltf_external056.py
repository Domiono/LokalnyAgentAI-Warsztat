import unittest,tempfile
from pathlib import Path
import gui,gltf_external056 as g
from gltf_fixture056 import FILES
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class GltfExternal(unittest.TestCase):
 def test_metadata(self):
  r=g.report(FILES['model.gltf'].decode(),'model.gltf',lambda p:len(FILES[p]) if p in FILES else None)
  self.assertIn('lokalne dostępne 2, brak pliku 1, za krótkie bufory 1, osadzone deklaracje 2, niepotwierdzone 2',r)
  self.assertIn('short.bin: za krótki (2 B < 5 B)',r);self.assertNotIn('example.com',r)
  with self.assertRaises(ValueError):g.report('{"asset":{"version":"1.0"}}','model.gltf',lambda p:None)
 def test_actual_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdź zasoby glTF w pliku model.gltf'})['answer']
   self.assertIn('za krótkie bufory 1',r);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
