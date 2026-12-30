import io,unittest,tempfile
from pathlib import Path
import gui
from agent import Workspace,Memory
import jpeg_info056 as m
from jpeg_fixture056 import JPEG
class NoModel:
 def complete(self,*a):raise AssertionError
class JPEGInfo(unittest.TestCase):
 def test_real_synthetic_jpeg(self):
  r=m.report(io.BytesIO(JPEG))
  self.assertIn('JPEG: 48 × 32 pikseli',r);self.assertIn('progresywny',r);self.assertIn('Orientacja EXIF: 6 (po zastosowaniu orientacji 32 × 48)',r)
  for raw in (b'not jpeg',JPEG[:30],b'\xff\xd8'+b'\xff'*1048576):
   with self.assertRaises(ValueError):m.report(io.BytesIO(raw))
 def test_actual_route(self):
  self.assertEqual(m.request('Sprawdź orientację zdjęcia w pliku photo.jpg'),'photo.jpg')
  self.assertIsNone(m.request('Zmień orientację zdjęcia w pliku photo.jpg'))
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'photo.jpg').write_bytes(JPEG);(root/'bad.jpg').write_bytes(b'invalid')
   memory=Memory(':memory:');s=gui.State(Workspace(root),memory,NoModel())
   self.assertIn('Orientacja EXIF: 6',s.action('chat_send',{'text':'Sprawdz wymiary JPEG w pliku photo.jpg'})['answer'])
   self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Sprawdz wymiary JPEG w pliku bad.jpg'})['answer'])
   self.assertEqual((root/'photo.jpg').read_bytes(),JPEG);memory.db.close()
