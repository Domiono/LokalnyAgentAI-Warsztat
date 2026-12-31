"""Real localhost service, concurrently submitted heavy PBR; real synthetic model child."""
import os,sys,subprocess,tempfile,time,urllib.request,urllib.error,json,threading,concurrent.futures,unittest
from pathlib import Path
SERVER=r'''
import subprocess,sys,os,json,time
from pathlib import Path
from managed_engine import ManagedEngine
from agent import Workspace,Memory
import gui,material_jobs
root=Path(os.environ["BOB_QA_ROOT"]);exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf"
exe.write_bytes(b"fixture");model.write_bytes(b"bielik")
children=[];trace=root/"trace.jsonl"
def record(data):
 with trace.open("a",encoding="utf-8") as f:f.write(json.dumps(data)+"\n")
def spawn(cmd,**kwargs):
 assert all(p.poll() is not None for p in children)
 p=subprocess.Popen([sys.executable,"-c","import time; data=bytearray(64*1024*1024); time.sleep(120)"],**kwargs);children.append(p);record({"start":Path(cmd[cmd.index("-m")+1]).name,"pid":p.pid});return p
class Client:
 def write_text(self,messages,**kwargs):return "QA rozmowa gotowa."
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root)
generate=material_jobs.generate
def gate(recipe,out):
 record({"compute":recipe["resolution"],"started":time.monotonic(),"child_alive":m.proc is not None and m.proc.poll() is None})
 result=generate(recipe,out)
 record({"computed":recipe["resolution"],"ended":time.monotonic()});return result
material_jobs.generate=gate
try:gui.serve(gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:
 m.stop()
 assert children and all(p.poll() is not None for p in children)
 print("PROCESSES_STOPPED PROFILE_UNCHANGED",flush=True)
'''
def measure(mode="fixed"):
 with tempfile.TemporaryDirectory() as td:
  d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
  here=Path(__file__).resolve().parent;cwd=here.parent if here.name=="tests" else here
  if mode=="baseline":cwd=here/"baseline"
  p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  stop=threading.Event();peak={"children":0,"server_mib":0.0,"child_mib":0.0}
  def sample():
   # Optional host evidence only; no native dependency or physical-phone claim.
   try:import psutil; proc=psutil.Process(p.pid)
   except (ImportError,Exception):return
   while not stop.is_set():
    try:
     c=proc.children(recursive=True);rss=sum(x.memory_info().rss for x in c)
     peak["children"]=max(peak["children"],len(c));peak["server_mib"]=max(peak["server_mib"],proc.memory_info().rss/2**20);peak["child_mib"]=max(peak["child_mib"],rss/2**20)
    except psutil.Error:pass
    stop.wait(.02)
  sampler=threading.Thread(target=sample,daemon=True);sampler.start()
  try:
   url=p.stdout.readline().strip().split("adres: ",1)[1];base,token=url.split("/#",1)
   def call(action,body):
    req=urllib.request.Request(base+"/api/"+action,data=json.dumps(body).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token},method="POST")
    start=time.monotonic()
    try:
     with urllib.request.urlopen(req,timeout=120) as r:return r.status,r.read(),time.monotonic()-start
    except urllib.error.HTTPError as e:return e.code,e.read(),time.monotonic()-start
   def parsed(r):
    assert r[0]==200,r
    return json.loads(r[1])
   z=parsed(call("chat_history",{}));epoch=z.get("chat_epoch068",0)
   warm=call("chat_stream",{"text":"Napisz opis: Początek rozmowy.","turn_epoch068":epoch});assert warm[0]==200 and b"QA rozmowa" in warm[1],warm
   time.sleep(.25) # synthetic child has genuinely allocated its memory
   history=parsed(call("chat_history",{}));epoch=history.get("chat_epoch068",0)
   body={"text":"Zrób materiał PBR drewna 1024","turn_epoch068":epoch}
   def entries():
    path=d/"trace.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines()] if path.exists() else []
   with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
    start=time.monotonic();first=pool.submit(call,"chat_stream",body)
    deadline=time.monotonic()+15
    while not any("compute" in e for e in entries()):
     if time.monotonic()>deadline:raise AssertionError(entries())
     time.sleep(.02)
    second=pool.submit(call,"chat_stream",body)
    one=first.result();two=second.result();elapsed=time.monotonic()-start
   stats=entries()
   assert one[0]==200 and b'1024' in one[1],one
   count=sum("compute" in e for e in stats)
   if mode=="fixed":
    assert two[0]==409 and "Nie wykonałem wiadomości" in two[1].decode(),two
    assert count==1,stats
    h=parsed(call("chat_history",{}));assert len(h["history"])==4
    h2=parsed(call("chat_history",{}));assert h2["chat_epoch068"]==h["chat_epoch068"]
    # New explicit send using refreshed turn is permitted; no sticky lock.
    reply=call("chat_stream",{"text":"Napisz opis: Następna rozmowa.","turn_epoch068":h["chat_epoch068"]})
    assert reply[0]==200 and b"QA rozmowa" in reply[1]
    h3=parsed(call("chat_history",{}));assert len(h3["history"])==6
    # Malformed bool must not be interpreted as an integer capability.
    assert call("chat_stream",{"text":"Nie wykonuj","turn_epoch068":True})[0]==409
    # Clear has its own new epoch and cannot accidentally validate the old view.
    clear=parsed(call("chat_clear",{}));assert clear["chat_epoch068"]>h3["chat_epoch068"]
    assert call("chat_stream",{"text":"Nie wykonuj","turn_epoch068":h3["chat_epoch068"]})[0]==409
    assert parsed(call("chat_history",{}))["history"]==[]
   else:
    assert two[0]==200 and count==2,stats
    assert len(parsed(call("chat_history",{}))["history"])==6
   assert call("close",{})[0]==200
   out,err=p.communicate(timeout=20);assert p.returncode==0 and "PROCESSES_STOPPED" in out,(out,err)
   print(json.dumps({"mode":mode,"compute_count":count,"elapsed_s":round(elapsed,3),"first_s":round(one[2],3),"second_s":round(two[2],3),"second_status":two[0],"observed_peak":peak,"trace":stats},ensure_ascii=False),flush=True)
  finally:
   stop.set();sampler.join(1)
   if p.poll() is None:p.terminate();p.wait(timeout=10)
class ChatAdmission(unittest.TestCase):
 def test_actual_concurrent_heavy_requests(self):measure()
if __name__=="__main__":
 if os.environ.get("BOB_ADMISSION_BASELINE")=="1":measure("baseline")
 else:unittest.main()
