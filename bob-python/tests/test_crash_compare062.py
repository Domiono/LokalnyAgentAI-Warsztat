from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from crash_compare062 import run,request,report
from crash_compare_fixture062 import FILES
class CrashTest(unittest.TestCase):
 def test_deltas(self):
  with TemporaryDirectory() as td:
   root=Path(td)
   for p,b in FILES.items():(root/p).write_bytes(b)
   a=run(SimpleNamespace(root=root),"old.log","new.log")
   for s in ("Pamięć (OOM): 2 → 0","Błąd natywny: 2 → 1","Utrata urządzenia graficznego: 0 → 1","Brak odpowiedzi (ANR): 0 → 1","nie liczba awarii","brak markera nie dowodzi naprawy"):self.assertIn(s,a)
   self.assertNotIn("example@example.invalid",a)
   self.assertEqual(FILES,{p:(root/p).read_bytes() for p in FILES})
   with self.assertRaises(ValueError):run(SimpleNamespace(root=root),"old.log","broken.log")
 def test_scope_and_empty(self):
  self.assertEqual(request("Porównaj awarie w logach ../x.log i new.log"),())
  self.assertEqual(request("Porównaj awarie w logach old.log i old.log"),())
  self.assertIn("Nie rozpoznałem",report("normal\n",""))
