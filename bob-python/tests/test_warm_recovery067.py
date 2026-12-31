"""Actual native localhost health server, real children and exact user-turn ownership."""
import os,sys,time,tempfile,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
from managed_engine import ManagedEngine
from model_stop059 import generation,observe
CHILD=r'''
import sys,socket
from pathlib import Path
port=int(sys.argv[1]);mode=Path(sys.argv[2]);marker=Path(sys.argv[3])
with socket.socket() as s:
 s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1);s.bind(("127.0.0.1",port));s.listen(4);marker.write_text("ready")
 while True:
  c,_=s.accept()
  with c:
   raw=c.recv(8192);assert b"GET /health" in raw
   status=mode.read_text()
   if status=="transient":mode.write_text("ok")
   with marker.with_suffix(".jsonl").open("a") as f:f.write(status+"\n")
   if status=="ok":c.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: 15\r\n\r\n{\"status\":\"ok\"}")
   else:c.sendall(b"HTTP/1.1 503 Service Unavailable\r\nContent-Length: 0\r\n\r\n")
'''
class WarmRecovery(unittest.TestCase):
 def test_transient_keeps_process_stale_restarts_once(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ):
   root=Path(td);exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf";mode=root/"mode"
   exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model");mode.write_text("ok")
   processes=[];queries=[];events=[]
   def spawn(cmd,**kwargs):
    self.assertTrue(all(p.poll() is not None for p in processes))
    marker=root/("ready-"+str(len(processes)));mode.write_text("ok")
    p=subprocess.Popen([sys.executable,"-c",CHILD,cmd[cmd.index("--port")+1],str(mode),str(marker)],**kwargs);processes.append(p)
    until=time.monotonic()+3
    while not marker.is_file() and time.monotonic()<until:time.sleep(.02)
    self.assertTrue(marker.is_file());return p
   class Client:
    def write_text(self,messages):queries.append((len(processes),messages[0]["content"]));return "QA"
   manager=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,client=lambda p:Client(),logdir=root)
   def turn(text):
    with observe(events.append,lambda:False),generation(manager) as model:
     return model.write_text([{"role":"user","content":text}])
   try:
    self.assertEqual(turn("first"),"QA")
    mode.write_text("transient");self.assertEqual(turn("second"),"QA")
    self.assertEqual(len(processes),1);self.assertIsNone(processes[0].poll())
    mode.write_text("stale");begin=time.monotonic();self.assertEqual(turn("third"),"QA")
    elapsed=time.monotonic()-begin
    self.assertLess(elapsed,4);self.assertEqual(len(processes),2);self.assertIsNotNone(processes[0].poll())
    self.assertEqual(queries,[(1,"first"),(1,"second"),(2,"third")])
    self.assertEqual((root/"ready-0.jsonl").read_text().splitlines(),["ok","transient","ok","stale","stale"])
    self.assertEqual((root/"ready-1.jsonl").read_text().splitlines(),["ok"])
    self.assertEqual(sum(event.get("model_loading") is True for event in events),2)
    self.assertEqual(manager.active,manager.preferred);self.assertEqual(model.read_bytes(),b"synthetic model")
    print("Actual native health: transient kept child, confirmed stale replaced before inference in",round(elapsed,3),"s, exact three requests, no overlap")
   finally:manager.stop()
if __name__=="__main__":unittest.main()
