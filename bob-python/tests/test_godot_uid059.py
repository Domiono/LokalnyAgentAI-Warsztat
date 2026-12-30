import unittest,tempfile
from pathlib import Path
from types import SimpleNamespace
import godot_uid059 as t
from godot_uid_fixture059 import FILES
class UID(unittest.TestCase):
 def test_audit(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)
   for n,b in FILES.items():(p/n).write_bytes(b)
   r=t.run(SimpleNamespace(root=p));self.assertIn('odczytane 3, powtarzające się identyfikatory 1, brak pliku bazowego 1, niepotwierdzone 1',r);self.assertIn('a.gd.uid, b.gd.uid',r);self.assertIn('Brak pliku bazowego: orphan.gd.uid',r)
   self.assertEqual({n:(p/n).read_bytes() for n in FILES},FILES)
 def test_intent(self):
  self.assertTrue(t.requested('Sprawdź duplikaty UID w projekcie Godot'));self.assertFalse(t.requested('Usuń duplikaty UID w projekcie Godot'))
