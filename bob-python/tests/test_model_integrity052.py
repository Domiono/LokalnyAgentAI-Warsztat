import hashlib,tempfile,unittest
from pathlib import Path
from model_integrity052 import check,requested
class Integrity(unittest.TestCase):
 def test_stream(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"test.gguf";data=b"streaming"*20000;p.write_bytes(data);sha=hashlib.sha256(data).hexdigest()
   self.assertIn("zgodna",check(p,len(data),sha))
   self.assertIn("Rozmiar pliku nie zgadza",check(p,len(data)+1,sha))
   p.write_bytes(b"x"+data[1:]);self.assertIn("nie zgadza",check(p,len(data),sha))
   self.assertEqual(p.read_bytes(),b"x"+data[1:])
  self.assertTrue(requested("Sprawdź plik modelu"))
  self.assertFalse(requested("Pobierz plik modelu"))
