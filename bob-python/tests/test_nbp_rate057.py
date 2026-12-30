import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,nbp_rate057 as t
class NoModel:
 def complete(self,*a):raise AssertionError
class Rates(unittest.TestCase):
 def test_rate(self):
  raw=b'{"table":"A","code":"EUR","rates":[{"no":"100/A/NBP/2026","effectiveDate":"2026-05-26","mid":4.2123}]}'
  e=t.parse(raw,'EUR')
  self.assertIn('100.50 EUR ≈ 423.34 PLN',t.answer('EUR','100.50',e,True))
  self.assertEqual(t.request('Jaki jest kurs euro?'),('EUR',None))
  self.assertEqual(t.request('Przelicz 100,50 EUR na PLN według NBP'),('EUR','100.50'))
  with self.assertRaises(ValueError):t.parse(raw,'USD')
  with self.assertRaises(ValueError):t.parse(raw.replace(b'4.2123',b'-1'),'EUR')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(t,'run',return_value=('NBP, tabela A: 1 EUR = 4.2123 PLN',t.url('EUR'))) as run:
    r=s.action('chat_send',{'text':'Jaki jest kurs euro?'});self.assertIn('NBP, tabela A',r['answer']);run.assert_called_once_with('EUR',None)
   m.db.close()
