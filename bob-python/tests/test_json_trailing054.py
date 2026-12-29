import tempfile,unittest,json
from pathlib import Path
from agent import Workspace
from json_trailing054 import repair,request,prepare
class Trailing(unittest.TestCase):
 def test_exact(self):
  self.assertEqual(request("Usuń końcowe przecinki w pliku config.json"),"config.json")
  raw='{"x": "keep,}", "y": [1,2,], "z": {"foo": true,},}\r\n'
  expected='{"x": "keep,}", "y": [1,2], "z": {"foo": true}}\r\n'
  self.assertEqual(repair(raw),(expected,3))
  self.assertEqual(json.loads(expected)["x"],"keep,}")
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"config.json";p.write_bytes(raw.encode())
   w=Workspace(d);change,count=prepare(w,"config.json")
   self.assertEqual(count,3);self.assertEqual(p.read_bytes(),raw.encode())
   w.apply(change["proposal"]);self.assertEqual(p.read_bytes(),expected.encode())
 def test_hold(self):
  for x in ('{,}','[,]','{"x":,}','{"x":1,,}','{"x":1,"x":2,}','{"x":1, bad}','{"x": NaN,}'):
   with self.subTest(x=x),self.assertRaises(ValueError):repair(x)
  self.assertEqual(repair('{"x":"x,}"}'),('{"x":"x,}"}',0))
