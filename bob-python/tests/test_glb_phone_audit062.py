import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_phone_audit062 as g
from glb_phone_audit_fixture062 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Audit(unittest.TestCase):
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for n,b in FILES.items():(d/n).write_bytes(b)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    r=s.action('chat_send',{'text':'Przeanalizuj model model.glb pod kątem wydajności na telefonie'})['answer']
    self.assertIn('2 trójkątów w instancjach',r);self.assertIn('RGBA8 4194304 B, z mipmapami 5592404 B',r);self.assertIn('Nie podano docelowego budżetu',r)
    r=s.action('chat_send',{'text':'Sprawdź model model.glb na telefon z budżetem 1 MiB i 1 trójkątów'})['answer']
    self.assertIn('tekstury 1 MiB z mipmapami — przekroczony; trójkąty w instancjach 1 — przekroczony',r)
    self.assertIn('Zmniejsz rozdzielczość',r);self.assertIn('Przygotuj LOD',r)
    r=s.action('chat_send',{'text':'Sprawdź model uv.glb na telefon'})['answer']
    self.assertIn('Geometria sceny: niepotwierdzona',r);self.assertIn('Najpierw popraw błędne indeksy',r);self.assertIn('Popraw nieliczbowe współrzędne UV0',r)
    self.assertIn('Nie potwierdziłem modelu GLB',s.action('chat_send',{'text':'Sprawdź model broken.glb na telefon'})['answer'])
    self.assertEqual(FILES,{n:(d/n).read_bytes() for n in FILES})
   finally:m.db.close()
 def test_commands(self):
  self.assertEqual(g.request('Sprawdz model model.glb na telefon z budzetem 1 MiB i 100 trojkatow'),('model.glb',1,100))
  self.assertIsNone(g.request('Sprawdź model model.glb na telefon i usuń'))
