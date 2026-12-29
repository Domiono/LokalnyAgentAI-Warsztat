import tempfile,unittest
from pathlib import Path
from agent import Workspace
from json_format052 import format_json,compact,prepare
class JsonFormatTests(unittest.TestCase):
 def test_lexical_identity_and_approval(self):
  with tempfile.TemporaryDirectory() as d:
   s=r'{"number":1.2300e+4,"str":"A  B \"quoted\"","nested":[{},[],{"x":true}],"unicode":"\u0041"}'
   p=Path(d)/'config.json';p.write_text(s)
   w=Workspace(d);prop=prepare(w,("config.json",False));self.assertEqual(p.read_text(),s)
   new=w.pending[prop["proposal"]]["text"];self.assertIn("\n  ",new);self.assertEqual(compact(new),compact(s))
   w.apply(prop["proposal"]);self.assertEqual(p.read_text(),new)
   prop=prepare(w,("config.json",True));w.apply(prop["proposal"]);self.assertEqual(p.read_text(),compact(s)+"\n")
   self.assertIsNone(prepare(w,("config.json",True)))
 def test_reject_duplicates_invalid_depth(self):
  for x in ('{"x":1,"\\u0078":2}', '{"x":NaN}', '[1,]', '['*65+'0'+']'*65):
   with self.assertRaises(ValueError):format_json(x)
 def test_unchanged_token_sequences(self):
  for source in ['{ "x": [" ","{}","a,b",":",1e-40] }','[]','{}','null','"literal string"']:
   self.assertEqual(compact(format_json(source)),compact(source))
   self.assertEqual(format_json(source,True),compact(source)+"\n")
