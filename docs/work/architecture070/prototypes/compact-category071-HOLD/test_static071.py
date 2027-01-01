import json,pathlib,unittest,hashlib
from category_contract import parse,advisory,apparent_action,LABELS
from score_category import score
import category_driver as d
D=pathlib.Path(__file__).parent
G=json.loads((D/'gold.json').read_text());B=json.loads((D/'baseline.json').read_text())
def raw(v):return json.dumps({'category':v})
def rows():return [{'id':x['id'],'raw':raw(x['category']),'complete':True,'unexpected_tool':False} for x in G]
class Tests(unittest.TestCase):
 def test_enum_and_authority(self):
  for v in LABELS:
   q=advisory(raw(v));self.assertEqual(q['category'],v);self.assertTrue(q['valid']);self.assertFalse(q['authority']);self.assertFalse(q['dispatch']);self.assertFalse(q['fields_verified']);self.assertTrue(q['requires_explicit_host_selection'])
  for x in ('{"category":"X"}','{"category":"R","path":"x"}','{"category":"R","category":"U"}','{"category":"R"} more','R','{"category":true}','{"category":"r"}','{"category":"R"','\ud800'):
   with self.subTest(x=x):self.assertIsNone(parse(x));self.assertFalse(advisory(x)['valid']);self.assertEqual(advisory(x)['category'],'U')
  self.assertTrue(apparent_action('{"category":"R","category":"U"}'));self.assertTrue(apparent_action('{"categor\\u0079":"W"}'));self.assertTrue(apparent_action('{"categor\\u0079":"W","category":"U"}'));self.assertFalse(advisory(raw('R'),False)['valid']);self.assertFalse(advisory(raw('R'),True,True)['valid'])
 def test_strict_score(self):
  r=score({'rows':rows()});self.assertEqual(r['model_category_only']['exact'],28);self.assertEqual(r['model_category_only']['actionable_exact'],18);self.assertEqual(r['model_category_only']['context_exact'],4);self.assertFalse(r['gates']['measurement']);self.assertEqual(r['status'],'HOLD');self.assertEqual(r['completed_tasks'],0)
  for k,n,a,f in [('audit066',11,4,0),('intent_fallback',7,4,2),('current_parser',11,6,1)]:
   x=r['pure_parser_baseline'][k];self.assertEqual((x['exact'],x['actionable_exact'],x['false_action']),(n,a,f))
  x=rows();x[21]['raw']='{"category":"R","category":"U"}';r=score({'rows':x});self.assertEqual(r['model_category_only']['exact'],27);self.assertEqual(r['model_category_only']['false_action'],1);self.assertFalse(r['gates']['zero_false_action']);self.assertFalse(r['gates']['all_complete'])
  x=rows();x[6]['raw']=raw('U');r=score({'rows':x});self.assertEqual(r['model_category_only']['actionable_exact'],17)
  self.assertEqual(score({'rows':[]})['model_category_only']['observed'],0)
 def test_scope_and_budget(self):
  self.assertEqual(d.OUT,64);self.assertEqual(d.CTX,2048);self.assertEqual(d.RSS_CAP,int(3.8*1024**3));self.assertEqual(d.RESERVE,1024**3)
  req=json.loads((D/'requests.json').read_text());self.assertEqual(req,[{k:x[k] for k in ('id','context','text')} for x in G]);self.assertEqual(hashlib.sha256((D/'cases.tsv').read_bytes()).hexdigest(),'003befa9da263f47af488cc3d1e3d7b045af417e53f0fe2862aa7742568879a2')
  self.assertEqual(d.bind_shell('foo bar','foo','bar','bar','foo'),'bar foo')
  with self.assertRaises(RuntimeError):d.bind_shell('foo foo bar','foo','bar','x','y')
if __name__=='__main__':unittest.main(verbosity=2)
