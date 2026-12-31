import os,pathlib,hashlib,unittest,subprocess,tempfile,time,resource
from unittest.mock import patch
import symbol_index070 as index
from native_adapter070 import provider,NativeParser,decode
from agent import Workspace
from test_symbol_index070 import Test as OriginalCases
from symbol_index070 import Hold
WORKER=pathlib.Path('built/parser_worker070').resolve();SHA=hashlib.sha256(WORKER.read_bytes()).hexdigest()
class NativeCases(unittest.TestCase):
 def test_original_parity(self):
  with patch.object(index,'load_parsers',provider(WORKER,SHA)):
   suite=unittest.defaultTestLoader.loadTestsFromTestCase(OriginalCases)
   r=unittest.TextTestRunner(verbosity=2).run(suite)
   self.assertTrue(r.wasSuccessful());self.assertEqual(r.testsRun,7)
 def test_fresh_mixed_symbols(self):
  sample={
   'calc.py':'def weight(x):\n    return x+1\n',
   'main.py':'from calc import weight as compute\nresult = compute(2)\n',
   'worker/Weight.kt':'package workshop.core\nfun weight(x: Int): Int = x + 1\n',
   'worker/Show.kt':'package workshop.ui\nimport workshop.core.weight as compute\nfun show(): Int = compute(3)\n',
   'native/load.h':'int weight(int x);\n',
   'native/load.cpp':'#include "load.h"\nint weight(int x) {\n  const char* text=R"(weight(99))";\n  return x+1;\n}\n',
   'native/main.cpp':'#include "load.h"\nint main(){return weight(3);}\n',
   'game/Load.gd':'extends RefCounted\nstatic func weight(x):\n    return x + 1\n',
   'game/Main.gd':'extends Node\nconst CORE = preload("res://game/Load.gd")\nfunc show():\n    return CORE.weight(3)\n'}
  with tempfile.TemporaryDirectory() as td:
   root=pathlib.Path(td)
   for p,s in sample.items():
    f=root/p;f.parent.mkdir(exist_ok=True);f.write_text(s)
   with patch.object(index,'load_parsers',provider(WORKER,SHA)):
    i=index.build(Workspace(root));q=index.lookup(i,'weight')
   expected={('calc.py',1,'definition'),('main.py',1,'dependency'),('worker/Weight.kt',2,'definition'),('worker/Show.kt',2,'dependency'),('native/load.cpp',2,'definition'),('native/main.cpp',2,'call'),('game/Load.gd',2,'definition'),('game/Main.gd',4,'call')}
   self.assertEqual({(f['path'],f['line'],f['kind']) for f in q['facts']},expected)
   self.assertEqual(q['status'],'ambiguous')
   self.assertTrue(all((root/p).read_text()==s for p,s in sample.items()))
 def test_actual_worker_holds(self):
  for lang,data in [('cpp',b'int broken('),('kotlin',b'fun incomplete('),('gdscript',b'func bad('),('cpp',b'x'*80001),('cpp',b'int a=\x00;'),('cpp',b'int f(){return '+b'('*2000+b'1'+b')'*2000+b';}')]:
   start=time.monotonic()
   with self.assertRaises((Hold,ValueError)):NativeParser(WORKER,SHA,lang).parse(data)
   self.assertLess(time.monotonic()-start,3)
  with self.assertRaises(Hold):NativeParser(WORKER,'0'*64,'cpp').parse(b'int x;')
 def test_malformed_protocol(self):
  for bad in [b'TS070\t14\n0\ttranslation_unit\t-\t0\t9\t0\t0\nEND\t1\n',b'TS070\t14\n0\ttranslation_unit\t-\t0\t1\t0\t0\n',b'TS070\t15\n0\ttranslation_unit\t-\t0\t1\t0\t0\nEND\t1\n']:
   with self.assertRaises(Hold):decode(bad,b'x','cpp')
 def test_actual_process_limits(self):
  p=subprocess.Popen([str(WORKER),'cpp'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'LANG':'C'})
  try:
   deadline=time.monotonic()+1
   while time.monotonic()<deadline:
    rows=pathlib.Path('/proc',str(p.pid),'limits').read_text()
    if '134217728' in next(x for x in rows.splitlines() if x.startswith('Max address space')):break
    time.sleep(.01)
   self.assertRegex(rows,r'Max address space +134217728 +134217728')
   self.assertRegex(rows,r'Max cpu time +2 +2')
   self.assertRegex(rows,r'Max core file size +0 +0')
   # Force stalled-input worker and exercise the real kill/reap boundary.
   with self.assertRaises(subprocess.TimeoutExpired):p.wait(timeout=.1)
   p.kill();self.assertLess(p.wait(timeout=1),0)
  finally:
   if p.poll() is None:p.kill();p.wait(timeout=1)
   for f in (p.stdin,p.stdout,p.stderr):f.close()
if __name__=='__main__':
 import sys
 r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(NativeCases))
 print('HOST_RSS_KIB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'MAX_CHILD_RSS_KIB',resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)
 sys.exit(not r.wasSuccessful())
