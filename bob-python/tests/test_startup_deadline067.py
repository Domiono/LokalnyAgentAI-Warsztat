"""Actual subprocess + actual silent localhost socket; scaled test deadline."""
import os,sys,time,tempfile,subprocess,unittest,socket
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from startup_deadline067 import StartupDeadline,StartupTimeout,MESSAGE
CHILD=r'''
import sys,socket,time
from pathlib import Path
port=int(sys.argv[1]);ready=sys.argv[2]=="ready"
with socket.socket() as s:
 s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(("127.0.0.1",port));s.listen(4)
 Path(sys.argv[3]).write_text("ready")
 while True:
  c,_=s.accept()
  with c:
   raw=c.recv(8192);assert b"GET /health" in raw
   Path(sys.argv[3]+".request").write_text("health")
   if ready:c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 15\r\n\r\n{\"status\":\"ok\"}")
   else:time.sleep(30)
'''
class Deadline(unittest.TestCase):
 def test_real_native_health_timeout_then_retry(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
   root=Path(td);exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf"
   exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model")
   processes=[];mode=["silent"];budget=[.7]
   def spawn(cmd,**kw):
    if processes:self.assertIsNotNone(processes[-1].poll())
    port=cmd[cmd.index("--port")+1]
    marker=root/("ready-"+str(len(processes)));p=subprocess.Popen([sys.executable,"-c",CHILD,port,mode[0],str(marker)],**kw);processes.append(p)
    # Wait until actual socket accepts connections; this tiny fixture delay
    # is before the production deadline starts, not part of the measured probe.
    until=time.monotonic()+3
    # Marker written after listen(), no synthetic socket request.
    while not marker.is_file() and time.monotonic()<until:time.sleep(.02)
    self.assertTrue(marker.is_file())
    return p
   manager=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,client=lambda p:object(),logdir=root,startup_deadline=lambda:StartupDeadline(budget[0]))
   try:
    begin=time.monotonic()
    with self.assertRaisesRegex(StartupTimeout,MESSAGE[:30]):manager.ensure()
    duration=time.monotonic()-begin
    self.assertGreaterEqual(duration,.7);self.assertLess(duration,3)
    self.assertIsNone(manager.proc);self.assertIsNotNone(processes[0].poll());self.assertIsNone(manager.client)
    self.assertEqual((root/"ready-0.request").read_text(),"health")
    self.assertEqual(model.read_bytes(),b"synthetic model");self.assertTrue(manager.preferred.samefile(model))
    mode[0]="ready";budget[0]=4
    self.assertIs(manager.ensure(),manager.client);self.assertEqual(len(processes),2);self.assertIsNone(processes[1].poll())
    self.assertTrue(manager.active.samefile(model));self.assertEqual((root/"ready-1.request").read_text(),"health")
    print("Actual silent HTTP child timed out and exited in",round(duration,3),"s (0.7s QA deadline + process spawn/cleanup); same profile recovered")
   finally:manager.stop()
 def test_deadline_monotonic_and_no_additional_probe(self):
  t=[0.0];d=StartupDeadline(1.0,lambda:t[0],lambda amount:t.__setitem__(0,t[0]+amount))
  d.wait(.2,lambda:None);self.assertGreaterEqual(t[0],.2)
  with self.assertRaises(StartupTimeout):d.wait(2,lambda:None)
  self.assertAlmostEqual(t[0],1.0);self.assertEqual(d.remaining(),0)
 def test_cancel_before_deadline(self):
  t=[0.0];d=StartupDeadline(1,lambda:t[0],lambda amount:t.__setitem__(0,t[0]+amount))
  def cancel():
   if t[0]>=.2:raise InterruptedError("cancel")
  with self.assertRaises(InterruptedError):d.wait(1,cancel)
  self.assertLess(t[0],1)
if __name__=="__main__":unittest.main()
