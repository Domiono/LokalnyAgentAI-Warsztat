import unittest,tempfile,json
from pathlib import Path
import gui,csv_json058 as t
from agent import Workspace,Memory
from csvjson_fixture058 import FILES,EXPECTED
class NoModel:
 def complete(self,*a):raise AssertionError
class CsvJson(unittest.TestCase):
 def test_shape(self):
  b,n,c=t.convert(FILES['list.csv']);self.assertEqual((n,c),(2,3));self.assertEqual(json.loads(b),EXPECTED)
  for raw in [FILES['bad.csv'],b'a;b\n1\n',b'__proto__;b\n1;2\n',b'a,;b\n1,;2\n']:
   with self.assertRaises(ValueError):t.convert(raw)
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Zamień CSV list.csv na output.json'});self.assertIn('2 rekordy danych, 3 kolumn',r['answer']);self.assertEqual(json.loads((root/'output.json').read_bytes()),EXPECTED)
   r=s.action('chat_send',{'text':'Zamień list.csv na existing.json'});self.assertIn('Nie nadpisałem',r['answer'])
   r=s.action('chat_send',{'text':'Zamień bad.csv na held.json'});self.assertIn('Nie potwierdziłem',r['answer']);self.assertFalse((root/'held.json').exists())
   self.assertEqual(FILES,{n:(root/n).read_bytes() for n in FILES});m.db.close()
