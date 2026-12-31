import io,time,tracemalloc,tempfile,unittest,hashlib
from pathlib import Path
from agent import Workspace
from wav_stream_fixture069 import cases
from wav_check055 import report,report_stream,run,LIMIT
class Stream(unittest.TestCase):
 def test_parity_and_bounds(self):
  fs=cases()
  for name,raw in fs.items():
   with self.subTest(name=name):
    if name in ("large.wav","mono.wav"):self.assertEqual(report(raw),report_stream(io.BytesIO(raw)))
    else:
     for fn in (lambda:report(raw),lambda:report_stream(io.BytesIO(raw))):
      with self.assertRaises((ValueError,OSError)):fn()
  # Oversized declared RIFF can be refused before allocating its body.
  oversized=b"RIFF"+(LIMIT+1).to_bytes(4,"little")+b"WAVE"
  with self.assertRaises(ValueError):report_stream(io.BytesIO(oversized))
 def test_actual_project_memory(self):
  raw=cases()["large.wav"]
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td);p=w.root/"large.wav";p.write_bytes(raw);sha=hashlib.sha256(raw).digest()
   def legacy():
    with p.open("rb") as f:return report(f.read(LIMIT+1))
   peaks=[];times=[];results=[]
   for fn in (legacy,lambda:run(w,"large.wav")):
    tracemalloc.start();start=time.perf_counter()
    try:results.append(fn());peaks.append(tracemalloc.get_traced_memory()[1]);times.append(time.perf_counter()-start)
    finally:tracemalloc.stop()
   self.assertEqual(*results);self.assertEqual(sha,hashlib.sha256(p.read_bytes()).digest())
   self.assertGreater(peaks[0],peaks[1]+6*1024*1024)
   print("WAV069 actual bytes",len(raw),"old/new traced peak",peaks,"elapsed",times,"exact",results[0],flush=True)
