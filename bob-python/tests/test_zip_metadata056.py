import unittest,io,tempfile
from pathlib import Path
import gui,zip_metadata056 as m
from agent import Workspace,Memory
from zip_fixture056 import ZIP
class NoModel:
 def complete(self,*a):raise AssertionError
class ZipMetadata(unittest.TestCase):
 def test_header_counts(self):
  r=m.report(m.inspect(lambda at,n:ZIP[at:at+n],len(ZIP)))
  self.assertIn('ZIP: 4 wpisów, katalogi 1',r)
  self.assertIn('ścieżki ryzykowne 1, powtórzone nazwy bez rozróżnienia wielkości liter 1',r)
  self.assertNotIn('outside.txt',r)
  for raw in (ZIP[:-1],b'not ZIP'):
   with self.assertRaises(ValueError):m.inspect(lambda a,n:raw[a:a+n],len(raw))
 def test_actual_route(self):
  self.assertEqual(m.request('Sprawdź zawartość archiwum w pliku test.zip'),'test.zip')
  self.assertIsNone(m.request('Rozpakuj archiwum w pliku test.zip'))
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'test.zip').write_bytes(ZIP);(root/'bad.zip').write_bytes(b'invalid')
   memory=Memory(':memory:');s=gui.State(Workspace(root),memory,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz metadane ZIP w pliku test.zip'})['answer']
   self.assertIn('ścieżki ryzykowne 1',r);self.assertEqual((root/'test.zip').read_bytes(),ZIP);self.assertFalse((root/'readme.txt').exists())
   self.assertIn('Nie potwierdziłem metadanych ZIP',s.action('chat_send',{'text':'Sprawdz metadane ZIP w pliku bad.zip'})['answer']);memory.db.close()
