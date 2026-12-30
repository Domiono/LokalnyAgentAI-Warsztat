import io,hashlib,unittest
from file_hash055 import request,report
class HashCheck(unittest.TestCase):
 def test_hash(self):
  raw=b'abc';h=hashlib.sha256(raw).hexdigest()
  self.assertEqual(request('Sprawdź SHA-256 pliku test.bin z '+h.upper()),('test.bin',h))
  self.assertIn('SHA-256 (3 B): '+h,report(io.BytesIO(raw),h))
  self.assertIn('NIEZGODNA',report(io.BytesIO(raw),'0'*64))
  self.assertIn('Zgodna',report(io.BytesIO(raw),h))
 def test_limit(self):
  class Endless:
   def read(self,n):return b'x'*n
  with self.assertRaises(ValueError):report(Endless())
