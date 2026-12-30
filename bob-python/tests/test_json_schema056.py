import unittest,tempfile
from pathlib import Path
import gui,json_schema056 as t
from agent import Workspace,Memory
from schema_fixture056 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Schema(unittest.TestCase):
 def test_schema(self):
  r=t.report(FILES['data.json'].decode(),FILES['schema.json'].decode())
  self.assertIn('brak wymaganych pól 1, błędne typy 1, niedozwolone dodatkowe pola 1',r)
  self.assertIn('brak: name',r);self.assertIn('typ: fps',r);self.assertNotIn('30',r)
  with self.assertRaises(ValueError):t.report(FILES['data.json'].decode(),FILES['bad.json'].decode())
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz JSON data.json wedlug schematu schema.json'});self.assertIn('błędne typy 1',r['answer'])
   self.assertIn('Nie potwierdziłem kontroli',s.action('chat_send',{'text':'Sprawdź JSON data.json według schematu bad.json'})['answer']);self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
