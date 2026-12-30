import unittest,tempfile
from pathlib import Path
import gui
from agent import Workspace,Memory
import text_encoding056 as t
class NoModel:
 def complete(self,*a):raise AssertionError
class Encoding(unittest.TestCase):
 def test_bom_and_mixed(self):
  raw=b'\xef\xbb\xbf'+b'SYNTHETIC\r\nfoo\nend'
  r=t.report(raw);self.assertIn('UTF-8 z BOM',r);self.assertIn('CRLF 1, LF 1, CR 0',r);self.assertIn('Mieszane',r);self.assertIn('Ostatni wiersz',r);self.assertNotIn('SYNTHETIC',r)
  for marker,enc,name in [(b'\xff\xfe','utf-16-le','LE'),(b'\xfe\xff','utf-16-be','BE')]:
   self.assertIn('UTF-16 '+name+' z BOM',t.report(marker+'Żółć\r'.encode(enc)))
 def test_unknown(self):
  for raw in [b'\xff',b'\xef\xbb\xbf\xff',b'\xff\xfeA']:
   self.assertIn('Nie potwierdziłem',t.report(raw))
  self.assertIn('UTF-32',t.report(b'\xff\xfe\x00\x00'))
  self.assertIn('znak NUL',t.report(b'a\x00b'))
  with self.assertRaises(ValueError):t.report(b'a'*80001)
 def test_ordinary_commands_and_actual_chat(self):
  self.assertEqual(t.request('Sprawdź kodowanie pliku main.gd?'),'main.gd')
  self.assertEqual(t.request('Pokaż zakończenia wierszy w pliku a.txt'),'a.txt')
  self.assertIsNone(t.request('Zmień kodowanie pliku main.gd'))
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);raw=b'\xef\xbb\xbfA\r\nB\nC';(root/'main.gd').write_bytes(raw)
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdź kodowanie pliku main.gd'})['answer']
   self.assertIn('CRLF 1, LF 1, CR 0',r);self.assertEqual((root/'main.gd').read_bytes(),raw);m.db.close()
