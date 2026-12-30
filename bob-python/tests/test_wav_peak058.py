import tempfile,unittest,struct
from pathlib import Path
from agent import Workspace,Memory
import gui,wav_peak058 as w
from wav_peak_fixture058 import FILES,VALUES
class NoModel:
 def complete(self,*a):raise AssertionError
class Peak(unittest.TestCase):
 def test_exact_gain(self):
  data,*meta=w.convert(FILES['voice.wav'],3);self.assertEqual(meta,[10000,23197,0,4,16000,2]);vals=[v[0] for v in struct.iter_unpack('<h',data[44:])];self.assertEqual(vals,[0,4639,-23197,11599,23197,-4639,0,0]);self.assertEqual(data[:44],FILES['voice.wav'][:44]);self.assertEqual(w.convert(FILES['voice.wav'],6)[2],16422)
  with self.assertRaises(ValueError):w.convert(FILES['silence.wav'],3)
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,b in FILES.items():(root/name).write_bytes(b)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());r=s.action('chat_send',{'text':'Normalizuj WAV voice.wav do output.wav na -3 dBFS'})['answer'];self.assertIn('szczyt 10000 → 23197',r);self.assertIn('Nie nadpisałem',s.action('chat_send',{'text':'Normalizuj voice.wav do existing.wav na -3 dBFS'})['answer']);self.assertIn('Nie potwierdziłem',s.action('chat_send',{'text':'Normalizuj silence.wav do held.wav na -3 dBFS'})['answer']);self.assertFalse((root/'held.wav').exists());self.assertEqual(FILES,{k:(root/k).read_bytes() for k in FILES});m.db.close()
