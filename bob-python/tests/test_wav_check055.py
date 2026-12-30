import io,struct,unittest,wave
from wav_check055 import report,request
def fixture():
 b=io.BytesIO()
 with wave.open(b,'wb') as w:
  w.setnchannels(1);w.setsampwidth(2);w.setframerate(8000);w.writeframes(struct.pack('<8000h',*([-32768,0]*4000)))
 return b.getvalue()
class WavCheck(unittest.TestCase):
 def test_levels(self):
  self.assertEqual(request('Sprawdź dźwięk w pliku test.wav'),'test.wav')
  self.assertIn('1 kanał(y), 8000 Hz, 1.000 s; próbki 8000; szczyt 100.00%; RMS 70.71%; próbki na granicy zakresu 4000',report(fixture()))
 def test_invalid(self):
  f=fixture()
  for raw in (f[:-1],b'bad',f[:20]+b'\x03\x00'+f[22:],f+b'junk'):
   with self.assertRaises(ValueError):report(raw)
