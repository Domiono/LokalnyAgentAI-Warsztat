import os, tempfile, pathlib, hashlib, unittest, time, resource
from agent import Workspace
from symbol_index070 import build,lookup,fresh_lookup,Hold
from symbol_find054 import declarations
FILES={
'engine/calc.py':'def tally(n):\n    return n + 4\n\ndef nested():\n    def tally(n):\n        return n - 2\n    return tally(1)\n',
'engine/__init__.py':'',
'viewer.py':'from engine.calc import (\n    tally as calc,\n)\n# tally(99)\ntext = "tally(99)"\nprint(calc(2))\n',
'core/Cost.kt':'package gear.core\nfun tally(n: Int): Int = n + 1\nfun label(): String = "tally(99)"\n',
'ui/Order.kt':'package gear.ui\nimport gear.core.tally as calc\nclass Order {\n    fun bill(n: Int): Int {\n        return calc(n)\n    }\n}\n',
'cpp/gear.h':'namespace shop { int tally(int n); }\n',
'cpp/gear.cpp':'#include "gear.h"\nnamespace shop { int tally(int n) { return n+1; } }\n',
'cpp/ui.cpp':'#include "gear.h"\n// tally(99)\nint main(){const char* x="tally(99)"; return shop::tally(2);}\n',
'game/gear.gd':'extends RefCounted\nstatic func tally(n):\n    return n + 1\n',
'game/ui.gd':'extends Node\nconst CORE = preload("res://game/gear.gd")\nfunc total():\n    # tally(99)\n    var s = "tally(99)"\n    return CORE.tally(2)\n',
}
class Test(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=pathlib.Path(self.tmp.name).resolve();self.write(FILES);self.w=Workspace(self.root)
 def write(self,files):
  for p,s in files.items():
   f=self.root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s,encoding='utf-8')
 def test_actual_multilang(self):
  before={p:hashlib.sha256((self.root/p).read_bytes()).hexdigest() for p in FILES}
  t=time.monotonic();i=build(self.w);elapsed=time.monotonic()-t
  q=lookup(i,'tally')
  actual={(f['path'],f['line'],f['kind']) for f in q['facts']}
  expected={('engine/calc.py',1,'definition'),('engine/calc.py',5,'definition'),('engine/calc.py',7,'call'),('viewer.py',1,'dependency'),('core/Cost.kt',2,'definition'),('ui/Order.kt',2,'dependency'),('cpp/gear.cpp',2,'definition'),('cpp/ui.cpp',3,'call'),('game/gear.gd',2,'definition'),('game/ui.gd',6,'call')}
  self.assertEqual(actual,expected)
  self.assertEqual(q['status'],'ambiguous');self.assertFalse(q['semantic_resolution'])
  dep=[f for f in i['facts'] if f['kind']=='dependency']
  self.assertIn(('viewer.py',['engine/calc.py']),[(f['path'],f['targets']) for f in dep])
  self.assertIn(('ui/Order.kt',['core/Cost.kt']),[(f['path'],f['targets']) for f in dep])
  self.assertIn(('game/ui.gd',['game/gear.gd']),[(f['path'],f['targets']) for f in dep])
  self.assertIn(('cpp/ui.cpp',['cpp/gear.h']),[(f['path'],f['targets']) for f in dep])
  self.assertEqual({(f['path'],f['kind']) for f in lookup(i,'calc')['facts']},{('viewer.py','dependency'),('viewer.py','call'),('ui/Order.kt','dependency'),('ui/Order.kt','call')})
  self.assertEqual(before,{p:hashlib.sha256((self.root/p).read_bytes()).hexdigest() for p in FILES})
  flat=self.w.search('tally'); flatloc={(x['path'],x['line']) for x in flat['matches']}
  precise={(p,l) for p,l,k in expected}
  print('MEASURE',len(precise),len(flatloc),len(flatloc&precise), 'actual index sec',round(elapsed,4),'RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 def test_scope_and_bytes(self):
  for mutation in ({'viewer.py':'print(2)\n'},{'new.py':'def tally(): pass\n'}):
   with self.assertRaises((ValueError,OSError)):build(self.w,checkpoint=lambda phase:self.write(mutation))
 def test_caps_and_parse(self):
  self.write({'broken.kt':'fun incomplete(\n'});self.assertRaises(Hold,build,self.w);(self.root/'broken.kt').unlink()
  self.write({'huge.py':'#'+('a'*80001)});self.assertRaises(ValueError,build,self.w);(self.root/'huge.py').unlink()
  self.write({f'extra/x{i}.py':'pass\n' for i in range(101)});self.assertRaises(Hold,build,self.w)
 def test_ambiguity_and_unknown(self):
  self.write({'gear.h':'int tally(int n);\n','other/Cost.kt':'package gear.core\nfun tally(n: Int): Int = n + 2\n','other.cpp':'#include "outside.h"\n'})
  i=build(self.w)
  for p in ('cpp/ui.cpp','ui/Order.kt','other.cpp'):
   f=next(x for x in i['facts'] if x['kind']=='dependency' and x['path']==p)
   self.assertEqual(f['resolution'],'unknown' if p=='other.cpp' else 'ambiguous')
  self.assertEqual(lookup(i,'tally','kotlin')['status'],'ambiguous')
 def test_fresh_no_stale_result(self):
  a=fresh_lookup(self.w,'tally','kotlin');self.assertEqual(sum(f['kind']=='definition' for f in a['facts']),1)
  self.write({'core/Cost.kt':'package gear.core\nfun total(n: Int): Int = n+1\n'})
  b=fresh_lookup(self.w,'tally','kotlin');self.assertEqual(sum(f['kind']=='definition' for f in b['facts']),0)
  self.assertEqual(next(f for f in b['facts'] if f['kind']=='dependency')['resolution'],'unknown')
 def test_scale_and_repeated_caps(self):
  self.write({f'generated/q{i}.cpp':f'int f{i}() {{ return {i}; }}\n'+('/*'+('a'*15000)+'*/\n') for i in range(80)})
  start=time.monotonic();i=build(self.w);print('SCALE',len(i['files']),i['bytes'],round(time.monotonic()-start,4),'RSS KiB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  self.assertEqual(len(i['files']),90)
  self.write({f'generated/q{i}.cpp':f'int f{i}() {{ return {i}; }}\n'+('/*'+('a'*30000)+'*/\n') for i in range(80)})
  self.assertRaises(Hold,build,self.w)
 def test_secret_and_symlink(self):
  self.write({'secret.py':'def tally(): pass\n','credmarker.py':'password = "ignored" # tally\n'})
  os.symlink(self.root/'viewer.py',self.root/'alias.py')
  i=build(self.w);self.assertNotIn('secret.py',i['files']);self.assertNotIn('alias.py',i['files'])
  self.assertFalse(any(f['path']=='credmarker.py' for f in i['facts']))
if __name__=='__main__':unittest.main(verbosity=2)
