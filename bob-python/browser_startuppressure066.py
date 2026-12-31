"""Real GUI/browser + real child processes, synthetic low RAM samples only."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import subprocess,sys,os,json
from pathlib import Path
from managed_engine import ManagedEngine
from agent import Workspace,Memory
import gui
root=Path(os.environ["BOB_QA_ROOT"])
exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf"
exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model")
processes=[];trace=root/"trace.jsonl";count=[0]
def record(data):
 with trace.open("a",encoding="utf-8") as f:f.write(json.dumps(data)+"\n")
def spawn(cmd,**kwargs):
 if processes:assert processes[-1].poll() is not None
 p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(120)"],**kwargs)
 processes.append(p);count[0]=0;record({"start":p.pid});return p
def ram():
 if not processes or processes[-1].poll() is not None:return 5*1024**3
 count[0]+=1
 value=128*1024**2 if len(processes)==1 or count[0]==1 else 2*1024**3
 record({"sample":value,"child":len(processes)});return value
class Client:
 def write_text(self,messages):
  assert len(processes)==2
  assert not any("Pierwszy tekst testowy" in row["content"] for row in messages)
  record({"completion":True})
  return "QA gotowa odpowiedź po ustąpieniu presji RAM."
m=ManagedEngine(exe,model,ram=ram,spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root)
try:
 gui.serve(gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:
 m.stop()
 assert processes and all(p.poll() is not None for p in processes)
 assert model.read_bytes()==b"synthetic model" and m.preferred.samefile(model)
 print("PROCESSES_STOPPED; PROFILE_UNCHANGED",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",script],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.goto(url);expect.set_options(timeout=60000)
   def send(q,i):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
    expect(page.locator("#chat-history .bubble")).to_have_count(i*2);expect(page.locator("#chat-send")).to_be_enabled()
    return page.locator("#chat-history .bubble").last
   ans=send("Napisz opis: Pierwszy tekst testowy.",1);expect(ans).to_contain_text("dwa kolejne pomiary")
   page.screenshot(path=str(ROOT/"pressure066-sustained.png"))
   ans=send("Napisz opis: Drugi tekst testowy.",2);expect(ans).to_contain_text("QA gotowa odpowiedź")
   page.screenshot(path=str(ROOT/"pressure066-recovered.png"))
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "PROCESSES_STOPPED; PROFILE_UNCHANGED" in stdout,(stdout,stderr)
  entries=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
  assert len([e for e in entries if "start" in e])==2 and len([e for e in entries if "completion" in e])==1
  assert [e["sample"] for e in entries if e.get("child")==1]==[128*1024**2]*2
  assert [e["sample"] for e in entries if e.get("child")==2]==[128*1024**2,2*1024**3]
  print("PASS actual browser: sustained low samples stop child; transient sample recovers; interrupted prompt excluded; no profile/weight changes.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
