import unittest,tempfile
from pathlib import Path
from agent import Workspace
from json_keys052 import check,requested,run
class Keys(unittest.TestCase):
 def test_scope_and_encoding(self):
  self.assertIn("JSON: 3",check('{"a":1,"a":2,"x":{"a":1,"\\u0061":2},"z":{"a":1},"a":3}'))
  self.assertIn("JSON: 0",check('{"x":{"a":1},"y":{"a":2}}'))
  self.assertIn("niepotwierdzony",check('{"a":1,"a":2} x'))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"settings.json";s='{"x":1,"x":2}';p.write_text(s);w=Workspace(d)
   self.assertIn("JSON: 1",run(w,requested("Sprawdź duplikaty kluczy w pliku settings.json")))
   self.assertEqual(p.read_text(),s)
  self.assertIsNone(requested("Zmień duplikaty kluczy w pliku settings.json"))
