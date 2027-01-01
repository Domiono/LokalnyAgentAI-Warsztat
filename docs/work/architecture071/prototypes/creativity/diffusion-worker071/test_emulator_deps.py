import json,pathlib,unittest
from provision_emulator_deps import missing_names,choose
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
if __name__=='__main__':unittest.main()
