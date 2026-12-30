import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,glb_uv061 as g
from glb_uv_fixture061 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Uv(unittest.TestCase):
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for n,b in FILES.items():(d/n).write_bytes(b)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    r=s.action('chat_send',{'text':'Sprawdź UV GLB w pliku uv.glb'})['answer']
    self.assertIn('sprawdzone prymitywy 2, bez UV0 1, niepotwierdzone 1',r)
    self.assertIn('Pary UV0 12; NaN/Inf 1; poza 0–1 1. Trójkąty o zerowym polu UV: 1/4; nieocenione 1.',r)
    self.assertIn('poza 0–1 może',r.lower())
    self.assertIn('Nie potwierdziłem danych UV',s.action('chat_send',{'text':'Sprawdź UV GLB w pliku broken.glb'})['answer'])
    self.assertEqual(FILES,{n:(d/n).read_bytes() for n in FILES})
   finally:m.db.close()
