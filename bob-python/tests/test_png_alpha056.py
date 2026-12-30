import unittest,tempfile
from pathlib import Path
import gui,png_alpha056 as a
from agent import Workspace,Memory
from alpha_fixture056 import ALPHA
class NoModel:
 def complete(self,*a):raise AssertionError
class Alpha(unittest.TestCase):
 def test_counts_bbox_and_crc(self):
  r=a.report(ALPHA);self.assertIn('całkowicie przezroczyste 39, częściowo przezroczyste 1, nieprzezroczyste 24 (z 64)',r);self.assertIn('x 1–5, y 1–6',r)
  bad=bytearray(ALPHA);bad[-1]^=1
  with self.assertRaises(ValueError):a.report(bytes(bad))
  with self.assertRaises(ValueError):a.report(ALPHA[:-12])
 def test_actual_route(self):
  self.assertEqual(a.request('Sprawdź przezroczystość obrazu w pliku alpha.png'),'alpha.png')
  self.assertIsNone(a.request('Usuń przezroczystość obrazu w pliku alpha.png'))
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'alpha.png').write_bytes(ALPHA);(root/'bad.png').write_bytes(ALPHA[:-12])
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   self.assertIn('x 1–5, y 1–6',s.action('chat_send',{'text':'Sprawdz kanal alfa PNG w pliku alpha.png'})['answer'])
   self.assertIn('Nie potwierdziłem kanału alfa',s.action('chat_send',{'text':'Sprawdz kanal alfa PNG w pliku bad.png'})['answer'])
   self.assertEqual((root/'alpha.png').read_bytes(),ALPHA);m.db.close()
