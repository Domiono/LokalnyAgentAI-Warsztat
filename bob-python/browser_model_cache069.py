"""Actual Windows UI, real localhost health and real owned subprocesses."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import subprocess,sys,os,json,time
from pathlib import Path
from managed_engine import ManagedEngine
from tests.test_warm_recovery067 import CHILD
from agent import Workspace,Memory
import gui
root=Path(os.environ["BOB_QA_ROOT"])
exe=root/"test-cpu";model=root/"bielik-15b-chat.gguf";mode=root/"mode"
exe.write_bytes(b"fixture");model.write_bytes(b"synthetic model");mode.write_text("ok")
processes=[];trace=root/"trace.jsonl"
def record(data):
 with trace.open("a",encoding="utf-8") as f:f.write(json.dumps(data)+"\n")
def spawn(cmd,**kwargs):
 assert all(p.poll() is not None for p in processes)
 # Inspect the exact argv constructed by production before replacing only
 # the unavailable model executable with a disposable native-health child.
 assert cmd.count("--cache-ram")==1 and cmd[cmd.index("--cache-ram")+1]=="0"
 assert cmd[cmd.index("--parallel")+1]=="1" and "--no-cache-prompt" not in cmd and "--cache-reuse" not in cmd
 assert cmd[cmd.index("-c")+1]=="4096"
 marker=root/("ready-"+str(len(processes)));mode.write_text("ok")
 p=subprocess.Popen([sys.executable,"-c",CHILD,cmd[cmd.index("--port")+1],str(mode),str(marker)],**kwargs)
 processes.append(p);record({"start":p.pid,"optional_cache_mib":int(cmd[cmd.index("--cache-ram")+1])})
 until=time.monotonic()+5
 while not marker.is_file() and time.monotonic()<until:time.sleep(.02)
 assert marker.is_file();return p
class Client:
 def write_text(self,messages,**kwargs):
  record({"completion":len(processes),"latest":messages[-1]["content"]})
  return "QA gotowa odpowiedź rozmowy."
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,client=lambda p:Client(),logdir=root,bounded_prompt_archive=True)
try:gui.serve(gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:
 m.stop();assert all(p.poll() is not None for p in processes)
 assert model.read_bytes()==b"synthetic model" and m.preferred.samefile(model)
 assert (root/"ready-0.jsonl").read_text().splitlines()==["ok","transient","ok","stale","stale"]
 assert (root/"ready-1.jsonl").read_text().splitlines()==["ok"]
 print("PROCESSES_STOPPED; PROFILE_UNCHANGED; NATIVE_HEALTH_CONFIRMED",flush=True)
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
    expect(page.locator("#chat-history .bubble").last).to_contain_text("QA gotowa odpowiedź")
   send("Napisz opis: pierwsza scena.",1)
   (d/"mode").write_text("transient");send("Napisz opis: druga scena.",2)
   page.screenshot(path=str(ROOT/"modelcache069-transient.png"))
   (d/"mode").write_text("stale");send("Napisz opis: trzecia scena.",3)
   page.screenshot(path=str(ROOT/"modelcache069-recovered.png"))
   page.on("dialog",lambda x:x.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "NATIVE_HEALTH_CONFIRMED" in stdout,(stdout,stderr)
  entries=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
  assert sum("start" in row for row in entries)==2
  assert [row["optional_cache_mib"] for row in entries if "start" in row]==[0,0]
  completions=[row for row in entries if "completion" in row]
  assert [row["completion"] for row in completions]==[1,1,2],completions
  assert all(f"{ordinal} scena" in row["latest"] for row,ordinal in zip(completions,["pierwsza","druga","trzecia"]))
  print("PASS Windows UI actual cache policy on both model starts; native transient/stale health: exact three turns once, second kept child, third restarted same profile before inference; no overlaps")
 finally:
  if p.poll() is None:p.terminate();p.communicate(timeout=10)
  for stream in (p.stdout,p.stderr):
   if stream is not None and not stream.closed:stream.close()
