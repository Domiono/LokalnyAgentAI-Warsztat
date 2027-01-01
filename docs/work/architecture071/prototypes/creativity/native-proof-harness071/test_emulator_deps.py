import json,pathlib,unittest,tempfile
from provision_emulator_deps import missing_names,choose,scope,label,identity
P=json.loads(pathlib.Path(__file__).with_name('emulator-deps-pins.json').read_text())['packages']
class Closure(unittest.TestCase):
 def test_valid(self):
  self.assertEqual(missing_names('libc.so.6 => /lib/libc.so.6 (0x123)\n\tlibasyncns.so.0 => not found\n'),{'libasyncns.so.0'})
  self.assertEqual(choose({'libasyncns.so.0','libsndfile.so.1'},P,{'libpulse0'}),['libasyncns0','libsndfile1'])
  self.assertEqual(missing_names('libpulse.so.0 => /scratch/libpulse.so.0 (0xdef)\n'),set())
 def test_unknown(self):
  with self.assertRaises(ValueError):choose({'libunknown.so.1'},P,set())
 def test_unresolved(self):
  with self.assertRaises(ValueError):choose({'libpulse.so.0'},P,{'libpulse0'})
 def test_malformed(self):
  with self.assertRaises(ValueError):missing_names('foo not found; unmanaged fatal')
 def test_path(self):
  with self.assertRaises(ValueError):missing_names('/tmp/libx.so => not found')
class Scope(unittest.TestCase):
 def test_scope_and_labels(self):
  with tempfile.TemporaryDirectory() as d:
   root=pathlib.Path(d).resolve();sdk=root/'standard';sdk.mkdir();scratch=root/'bob-proofharness071-123-1';scratch.mkdir();env={'ANDROID_HOME':str(sdk),'RUNNER_TEMP':str(root),'GITHUB_RUN_ID':'123','GITHUB_RUN_ATTEMPT':'1'}
   scope(scratch,sdk,env);self.assertEqual(label(sdk/'emulator/e',scratch,sdk),'standard-sdk/emulator/e');self.assertEqual(label(scratch/'emulator-deps/x',scratch,sdk),'owned-scratch/emulator-deps/x')
   with self.assertRaises(ValueError):scope(scratch,sdk,{**env,'GITHUB_RUN_ATTEMPT':'2'})
   with self.assertRaises(ValueError):scope(scratch,root,env)
   with self.assertRaises(ValueError):label(root/'foreign',scratch,sdk)
   with self.assertRaises(ValueError):identity(sdk)
   (sdk/'emulator').mkdir();(sdk/'emulator/emulator').write_bytes(b'wrong');(sdk/'emulator/source.properties').write_text('Pkg.Revision=37.3.10\n')
   with self.assertRaises(ValueError):identity(sdk)
if __name__=='__main__':unittest.main()
