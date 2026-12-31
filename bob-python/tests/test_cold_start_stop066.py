"""Real managed process cancellation during cold loading, not inference."""
import os,sys,time,tempfile,subprocess,threading,unittest
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from model_stop059 import observe,generation,Cancelled,MESSAGE

class ColdStop(unittest.TestCase):
 def test_cold_cancel_real_process_and_resume(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
   root=Path(td);exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf"
   exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model")
   processes=[];entered=threading.Event();cancel=threading.Event();events=[];ready=False
   def spawn(cmd,**kw):
    p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(60)"],**kw);processes.append(p);return p
   def health(port,key):
    entered.set();return ready
   manager=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,health=health,client=lambda p:object(),logdir=root)
   def click():
    self.assertTrue(entered.wait(5));cancel.set()
   t=threading.Thread(target=click);t.start()
   now=time.monotonic()
   try:
    with observe(events.append,cancel.is_set),self.assertRaisesRegex(Cancelled,MESSAGE[:20]):
     with generation(manager):self.fail("Generated despite cancellation")
    self.assertLess(time.monotonic()-now,3)
    self.assertEqual(len(processes),1);self.assertIsNotNone(processes[0].poll())
    self.assertIsNone(manager.proc);self.assertIsNone(manager.active)
    self.assertTrue(manager.preferred.samefile(model));self.assertEqual(model.read_bytes(),b"synthetic model")
    self.assertEqual(events,[{"model_active":True,"model_loading":True}])
    # Stop before spawn on the next cancelled ticket, no replacement touched.
    with observe(events.append,cancel.is_set),self.assertRaises(Cancelled):
     with generation(manager):self.fail("Unexpected start")
    self.assertEqual(len(processes),1)
    ready=True;cancel.clear()
    with observe(events.append,cancel.is_set),generation(manager) as model_client:
     self.assertIs(model_client,manager.client)
    self.assertEqual(len(processes),2);self.assertIsNone(processes[1].poll())
    self.assertEqual(manager.active,manager.preferred)
   finally:t.join(timeout=5);manager.stop()
if __name__=="__main__":unittest.main()
