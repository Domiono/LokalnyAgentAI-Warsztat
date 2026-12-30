import tempfile,unittest
from pathlib import Path
from agent import Workspace
from json_scalar055 import request,repair,prepare
class JsonScalar(unittest.TestCase):
 def test_exact(self):
  raw=' {\r\n"nested":{"max_fps":99},"max_\\u0066ps":60, "vsync":false, "label":"60"\r\n}\r\n'
  expected=raw.replace('":60','":30')
  self.assertEqual(repair(raw,'max_fps','30'),expected)
  self.assertEqual(repair(raw,'vsync','true'),raw.replace('false','true'))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'config.json';p.write_bytes(raw.encode())
   w=Workspace(d);change=prepare(w,request('Ustaw klucz max_fps w pliku config.json na 30'))
   self.assertEqual(p.read_bytes(),raw.encode())
   w.apply(change['proposal']);self.assertEqual(p.read_bytes(),expected.encode())
 def test_hold(self):
  for src,k,v in [('{"x":1,"x":2}','x','3'),('{"x":{"a":1,"a":2},"y":2}','y','3'),('{"x":true}','x','1'),('{"x":[1]}','x','2'),('{"x":1}','y','2'),('{"api_token":1}','api_token','2'),('{"x":1}','x','NaN'),('{"x":1}','x','001')]:
   with self.subTest(src=src,k=k,v=v),self.assertRaises(ValueError):repair(src,k,v)
  self.assertEqual(repair('{"x":1}','x','1'),'{"x":1}')
 def test_exact_stale(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'config.json';p.write_bytes(b'{"max_fps":60}\r\n')
   w=Workspace(d);change=prepare(w,('max_fps','config.json','30'))
   p.write_bytes(b'{"max_fps":60}\n')
   with self.assertRaises(ValueError):w.apply(change['proposal'])
   self.assertEqual(p.read_bytes(),b'{"max_fps":60}\n')
