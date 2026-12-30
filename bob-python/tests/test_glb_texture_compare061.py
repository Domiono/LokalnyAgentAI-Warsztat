import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui
from glb_texture_compare_fixture061 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Compare(unittest.TestCase):
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for n,b in FILES.items():(d/n).write_bytes(b)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    r=s.action('chat_send',{'text':'Porównaj pamięć tekstur GLB przed.glb i po.glb'})['answer']
    self.assertIn('RGBA8: 278528 → 81920 B (-70,6%)',r)
    self.assertIn('Unikalne osadzone zakresy obrazów: 2 → 2; powielone: 1 → 1',r)
    self.assertIn('nie rzeczywista pamięć GPU',r)
    self.assertIn('Nie potwierdziłem pełnego',s.action('chat_send',{'text':'Porównaj pamięć tekstur GLB zewnetrzny.glb i po.glb'})['answer'])
    self.assertIn('Nie potwierdziłem pełnego',s.action('chat_send',{'text':'Porównaj pamięć tekstur GLB po.glb i po.glb'})['answer'])
    self.assertEqual(FILES,{n:(d/n).read_bytes() for n in FILES})
   finally:m.db.close()
