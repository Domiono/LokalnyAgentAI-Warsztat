import unittest,tempfile
from pathlib import Path
import svg_info056 as s,gui
from agent import Workspace,Memory
from svg_fixture056 import GOOD,BAD
class NoModel:
 def complete(self,*a):raise AssertionError
class SVG(unittest.TestCase):
 def test_metadata(self):
  r=s.report(GOOD);self.assertIn('szerokość 32px, wysokość 48; viewBox 0 0 32 48. Elementy 8',r)
  self.assertIn('wewnętrzne 1, poza dokumentem 1, osadzone data 1, puste 0',r)
  self.assertIn('script/foreignObject 2; atrybuty on* 1; style/CSS 2',r)
  self.assertNotIn('example.com',r)
  with self.assertRaises(ValueError):s.report(BAD)
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'icon.svg').write_bytes(GOOD);(root/'bad.svg').write_bytes(BAD);m=Memory(':memory:');st=gui.State(Workspace(root),m,NoModel())
   r=st.action('chat_send',{'text':'Sprawdź plik SVG icon.svg'});self.assertIn('Elementy 8',r['answer'])
   self.assertIn('Nie potwierdziłem SVG',st.action('chat_send',{'text':'Sprawdź plik SVG bad.svg'})['answer']);self.assertEqual((root/'icon.svg').read_bytes(),GOOD);m.db.close()
