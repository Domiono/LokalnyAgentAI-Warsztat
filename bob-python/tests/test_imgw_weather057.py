import unittest,tempfile,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,imgw_weather057 as t
class NoModel:
 def complete(self,*a):raise AssertionError
class Weather(unittest.TestCase):
 def test_station(self):
  raw=json.dumps([{'stacja':'Kraków','data_pomiaru':'2026-12-29','godzina_pomiaru':'7','temperatura':'-2.1','wilgotnosc_wzgledna':'90'}]).encode()
  rows=t.parse(raw)
  self.assertIn('stacja Kraków: temperatura -2.1 °C, pomiar 2026-12-29, godzina raportowana 07:00',t.answer(rows,'Krakowie',False))
  self.assertIn('Wilgotność względna 90%',t.answer(rows,'Kraków',True))
  self.assertIn('Nie potwierdziłem jednej stacji',t.answer(rows,'Nieznana',False))
  self.assertIn('Nie potwierdziłem jednej stacji',t.answer(rows+rows,'Kraków',False))
  with self.assertRaises(ValueError):t.parse(b'[]')
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(t,'run',return_value=('IMGW-PIB — stacja Kraków',t.URL)) as run:
    r=s.action('chat_send',{'text':'Jaka jest pogoda w Krakowie?'});self.assertIn('IMGW-PIB',r['answer']);run.assert_called_once_with('Krakowie')
   m.db.close()
