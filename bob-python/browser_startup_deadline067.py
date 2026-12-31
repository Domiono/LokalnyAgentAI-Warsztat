"""Actual GUI + real sleeping localhost health child, scaled QA deadline."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import subprocess,sys,os,json,time
from pathlib import Path
from managed_engine import ManagedEngine
from startup_deadline067 import StartupDeadline
from tests.test_startup_deadline067 import CHILD
from agent import Workspace,Memory
import gui
root=Path(os.environ["BOB_QA_ROOT"])
exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf"
exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model")
processes=[];trace=root/"trace.jsonl"
def record(data):
 with trace.open("a",encoding="utf-8") as f:f.write(json.dumps(data)+"\n")
def spawn(cmd,**kwargs):
 if processes:assert processes[-1].poll() is not None
 index=len(processes);marker=root/("ready-"+str(index))
 p=subprocess.Popen([sys.executable,"-c",CHILD,cmd[cmd.index("--port")+1],"silent" if index==0 else "ready",str(marker)],**kwargs)
 processes.append(p);record({"start":p.pid,"index":index})
 until=time.monotonic()+5
 while not marker.is_file() and time.monotonic()<until:time.sleep(.02)
 assert marker.is_file()
 return p
class Client:
 def write_text(self,messages):
  assert len(processes)==2
  assert not any("Pierwszy tekst testowy" in row["content"] for row in messages)
  record({"completion":True})
  return "QA gotowa odpowiedź po odzyskaniu silnika."
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,client=lambda p:Client(),logdir=root,startup_deadline=lambda:StartupDeadline(.9 if len(processes)==1 else 5))
try:gui.serve(gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:
 m.stop()
 assert processes and all(p.poll() is not None for p in processes)
 assert model.read_bytes()==b"synthetic model" and m.preferred.samefile(model)
 assert all((root/("ready-"+str(i)+".request")).read_text()=="health" for i in range(2))
 print("PROCESSES_STOPPED; PROFILE_UNCHANGED; ACTUAL_HEALTH_REQUESTS",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.goto(url);expect.set_options(timeout=60000)
   def send(q,i):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
    expect(page.locator("#chat-history .bubble")).to_have_count(i*2);expect(page.locator("#chat-send")).to_be_enabled()
    return page.locator("#chat-history .bubble").last
   ans=send("Napisz opis: Pierwszy tekst testowy.",1);expect(ans).to_contain_text("nie potwierdził gotowości w wyznaczonym czasie")
   page.screenshot(path=str(ROOT/"deadline067-expired.png"))
   ans=send("Napisz opis: Drugi tekst testowy.",2);expect(ans).to_contain_text("QA gotowa odpowiedź")
   page.screenshot(path=str(ROOT/"deadline067-recovered.png"))
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "ACTUAL_HEALTH_REQUESTS" in stdout,(stdout,stderr)
  entries=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
  assert len([e for e in entries if "start" in e])==2 and len([e for e in entries if "completion" in e])==1
  print("PASS actual browser: native silent health cutoff, confirmed child exit, same profile new child completes, prior failed prompt excluded")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
