import io,struct,wave,unittest
import wav_mono059 as m
from wav_mono_fixture059 import FILES
class Mono(unittest.TestCase):
 def test_exact(self):
  out,frames,rate,saved=m.convert(FILES['stereo.wav'])
  self.assertEqual((frames,rate,saved),(5,16000,10))
  with wave.open(io.BytesIO(out),'rb') as f:
   self.assertEqual((f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes()),(1,2,16000,5))
   self.assertEqual(struct.unpack('<5h',f.readframes(5)),(32767,-32768,0,-1,2))
 def test_held(self):
  with self.assertRaises(ValueError):m.convert(FILES['already.wav'])
  with self.assertRaises(ValueError):m.convert(b'invalid')
  self.assertEqual(m.request('Zamień WAV stereo.wav na mono jako copy.wav'),('stereo.wav','copy.wav'))
