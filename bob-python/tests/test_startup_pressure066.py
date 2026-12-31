"""Confirmed pressure only, real subprocess cleanup and retry."""
import time,os,sys,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from startup_pressure066 import StartupPressure,Pressure,FLOOR,MESSAGE
class TestPressure(unittest.TestCase):
 def test_hysteresis(self):
  now=[0.0];p=StartupPressure(lambda:now[0])
  self.assertTrue(p.observe(FLOOR))
  now[0]=.2;self.assertTrue(p.observe(FLOOR));self.assertFalse(p.observe(FLOOR+1))
  now[0]=1;self.assertTrue(p.observe(FLOOR));now[0]=1.7;self.assertTrue(p.observe(FLOOR))
  self.assertFalse(p.observe(None));now[0]=3;self.assertTrue(p.observe(0))
  now[0]=3.75
  with self.assertRaisesRegex(Pressure,MESSAGE[:18]):p.observe(0)
 def test_real_process_confirmed_and_transient_ready(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
   root=Path(td);exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf"
   exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model")
   processes=[];samples=[];mode=["sustained"];count=[0]
   def spawn(cmd,**kw):
    if processes:self.assertIsNotNone(processes[-1].poll())
    p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"],**kw);processes.append(p);return p
   def ram():
    if not processes or processes[-1].poll() is not None:return 5*1024**3
    count[0]+=1
    value=128*1024**2 if mode[0]=="sustained" or mode[0]=="transient" and count[0]==1 else 2*1024**3
    samples.append(value);return value
   def health(port,key):return mode[0]=="transient"
   manager=ManagedEngine(exe,model,ram=ram,spawn=spawn,health=health,client=lambda p:object(),logdir=root)
   t0=time.monotonic()
   try:
    with self.assertRaisesRegex(Pressure,MESSAGE[:18]):manager.ensure()
    self.assertGreaterEqual(time.monotonic()-t0,.75);self.assertLess(time.monotonic()-t0,4)
    self.assertEqual(len(samples),2);self.assertIsNotNone(processes[0].poll());self.assertIsNone(manager.proc)
    mode[0]="transient";count[0]=0;samples.clear()
    self.assertIs(manager.ensure(),manager.client)
    self.assertEqual(samples,[128*1024**2,2*1024**3])
    self.assertIsNone(processes[1].poll());self.assertTrue(manager.active.samefile(model))
    # Once ready, later low memory does not abort active requests.
    mode[0]="sustained";before=list(samples)
    self.assertIs(manager.ensure(),manager.client)
    self.assertEqual(samples,before);self.assertIsNone(processes[1].poll())
    self.assertTrue(manager.preferred.samefile(model));self.assertEqual(model.read_bytes(),b"synthetic model")
   finally:manager.stop()
if __name__=="__main__":unittest.main()
