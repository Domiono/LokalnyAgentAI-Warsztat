import unittest,tempfile
from pathlib import Path
import gui,godot_exports057 as t
from agent import Workspace,Memory
from exports_fixture057 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Exports(unittest.TestCase):
 def test_metadata(self):
  r=t.report(FILES['config.gd'].decode(),FILES['main.tscn'].decode(),'config.gd')
  self.assertIn('Eksportowane parametry: 3, wpisane na korzeniu sceny 1, bez jawnej wartości w scenie 2',r)
  self.assertIn('Bez wpisu: title, health',r);self.assertIn('Nieobsługiwane deklaracje @export: 1',r)
  with self.assertRaises(ValueError):t.report(FILES['config.gd'].decode(),FILES['wrong.tscn'].decode(),'config.gd')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz parametry eksportowane skryptu config.gd w scenie main.tscn'});self.assertIn('Bez wpisu: title, health',r['answer'])
   self.assertIn('Nie potwierdziłem eksportów',s.action('chat_send',{'text':'Sprawdz parametry eksportowane skryptu config.gd w scenie wrong.tscn'})['answer'])
   self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
