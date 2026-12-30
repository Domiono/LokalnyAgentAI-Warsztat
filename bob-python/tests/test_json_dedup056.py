import unittest,tempfile,json
from pathlib import Path
from agent import Workspace
import json_dedup056 as j
RAW=b'{"max_fps":60, "x":"keep,}", "max_fps":60, "y":{"max_fps":99}}\r\n'
EXPECTED=b'{ "x":"keep,}", "max_fps":60, "y":{"max_fps":99}}\r\n'
class Dedup(unittest.TestCase):
 def test_exact(self):
  self.assertEqual(j.repair(RAW.decode()),(EXPECTED.decode(),1))
  self.assertEqual(json.loads(RAW),json.loads(EXPECTED))
  self.assertEqual(j.repair('{"x":true, "x":true, "x":true}'),('{ "x":true}',2))
  self.assertEqual(j.repair('{"x":1}'),('{"x":1}',0))
 def test_hold(self):
  for src in ('{"x":1,"x":2}','{"x":1,"x":1.0}','{"x":"same","x":"same"}','{"api_key":1,"api_key":1}','{"x":{"y":1,"y":1}}','{"x":1,"x":1,}','{"x":NaN,"x":NaN}'):
   with self.subTest(src=src),self.assertRaises(ValueError):j.repair(src)
 def test_approval_and_stale(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'data.json';p.write_bytes(RAW);w=Workspace(d);change,count=j.prepare(w,'data.json')
   self.assertEqual(count,1);self.assertEqual(p.read_bytes(),RAW)
   p.write_bytes(RAW.replace(b'\r\n',b'\n'))
   with self.assertRaises(ValueError):w.apply(change['proposal'])
   self.assertEqual(p.read_bytes(),RAW.replace(b'\r\n',b'\n'));p.write_bytes(RAW)
   change,count=j.prepare(w,'data.json');w.apply(change['proposal']);self.assertEqual(p.read_bytes(),EXPECTED)
