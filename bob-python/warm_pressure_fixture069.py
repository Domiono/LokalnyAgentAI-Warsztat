"""Actual local child / loopback model protocol, synthetic RAM telemetry only."""
import os,sys,time,json,subprocess
from pathlib import Path
from managed_engine import ManagedEngine
from agent import Workspace,Memory
from gui import State
MIB=1024**2
CHILD=r'''
import sys,os,json,threading
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
port,key,root,idx=int(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),int(sys.argv[4])
# Disposable fixture cannot stay resident indefinitely even if UI test crashes.
watchdog=threading.Timer(180,lambda:os._exit(1));watchdog.daemon=True;watchdog.start()
def rss():
 if os.name!="nt":
  return int(next(l.split()[1] for l in Path("/proc/self/status").read_text().splitlines() if l.startswith("VmRSS:")))*1024
 import ctypes
 from ctypes import wintypes
 class Counters(ctypes.Structure):
  _fields_=[("cb",wintypes.DWORD),("faults",wintypes.DWORD)]+[(s,ctypes.c_size_t) for s in ("peak_ws","ws","peak_pool_paged","pool_paged","peak_pool_nonpaged","pool_nonpaged","pagefile","peak_pagefile")]
 stats=Counters();stats.cb=ctypes.sizeof(stats)
 ctypes.windll.kernel32.GetCurrentProcess.restype=wintypes.HANDLE
 read_mem=ctypes.windll.psapi.GetProcessMemoryInfo
 read_mem.argtypes=[wintypes.HANDLE,ctypes.POINTER(Counters),wintypes.DWORD];read_mem.restype=wintypes.BOOL
 assert read_mem(ctypes.windll.kernel32.GetCurrentProcess(),ctypes.byref(stats),stats.cb)
 return stats.ws
before=rss();memory=bytearray(96*1024**2)
for i in range(0,len(memory),4096):memory[i]=7
after=rss();assert after-before>=80*1024**2,(before,after)
def record(v):
 with (root/"wire.jsonl").open("a",encoding="utf-8") as f:f.write(json.dumps(v,ensure_ascii=False)+"\n")
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def reply(self,value):
  data=json.dumps(value,ensure_ascii=False).encode()
  self.send_response(200);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(data)));self.end_headers();self.wfile.write(data)
 def authorized(self):
  if self.headers.get("Authorization")!="Bearer "+key:
   self.send_error(403);return False
  return True
 def do_GET(self):
  if not self.authorized():return
  assert self.path=="/health";record({"health":idx});self.reply({"status":"ok"})
 def do_POST(self):
  if not self.authorized():return
  n=int(self.headers["Content-Length"]);assert 0<n<524288
  body=json.loads(self.rfile.read(n))
  if self.path=="/apply-template":self.reply({"prompt":"QA"});return
  if self.path=="/tokenize":self.reply({"tokens":[1]});return
  assert self.path=="/v1/chat/completions"
  record({"completion":idx,"messages":body["messages"]})
  self.reply({"choices":[{"finish_reason":"stop","message":{"content":"QA gotowa odpowiedź rozmowy."}}]})
with HTTPServer(("127.0.0.1",port),Handler) as server:
 (root/("ready-"+str(idx)+".json")).write_text(json.dumps({"pid":os.getpid(),"before":before,"after":after}),encoding="utf-8")
 server.serve_forever()
'''
class Fixture:
 def __init__(self,root):
  self.root=Path(root).resolve();self.mode_file=self.root/"mode.txt";self.mode("normal")
  self.processes=[];self.last_mode=None;self.count=0;self.samples=[]
  self.engine=self.root/"test-cpu";self.engine.write_bytes(b"fixture")
  self.model=self.root/"bielik-15b-chat.gguf";self.model.write_bytes(b"synthetic model")
  self.manager=ManagedEngine(self.engine,self.model,ram=self.ram,spawn=self.spawn,logdir=self.root)
  self.state=State(Workspace(self.root),Memory(str(self.root/"memory.sqlite")),self.manager)
 def mode(self,value):self.mode_file.write_text(value,encoding="utf-8")
 def ram(self):
  if not self.processes or self.processes[-1].poll() is not None:return 5*1024**3
  mode=self.mode_file.read_text(encoding="utf-8")
  if mode!=self.last_mode:self.count=0;self.last_mode=mode
  self.count+=1
  value=None if mode=="unknown" else 128*MIB if mode=="sustained" or mode=="transient" and self.count==1 else 2*1024**3
  self.samples.append((mode,value))
  return value
 def spawn(self,cmd,**kw):
  assert all(p.poll() is not None for p in self.processes)
  idx=len(self.processes)
  p=subprocess.Popen([sys.executable,"-c",CHILD,cmd[cmd.index("--port")+1],cmd[cmd.index("--api-key")+1],str(self.root),str(idx)],**kw)
  self.processes.append(p)
  marker=self.root/("ready-"+str(idx)+".json");until=time.monotonic()+10
  while not marker.is_file() and time.monotonic()<until:
   if p.poll() is not None:raise AssertionError("real fixture child exited")
   time.sleep(.02)
  assert marker.is_file();e=json.loads(marker.read_text(encoding="utf-8"));assert e["pid"]==p.pid and e["after"]-e["before"]>=80*MIB
  return p
 def wire(self):
  file=self.root/"wire.jsonl"
  return [json.loads(x) for x in file.read_text(encoding="utf-8").splitlines()] if file.exists() else []
 def completions(self):return [r for r in self.wire() if "completion" in r]
 def close(self):
  try:self.manager.stop();assert all(p.poll() is not None for p in self.processes)
  finally:self.state.m.db.close()
