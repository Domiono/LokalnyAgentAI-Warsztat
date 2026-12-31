"""Actual chat browser + real child processes, delayed health fixture."""
import os,sys,subprocess,tempfile,shutil,time,json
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
processes=[];trace=root/"trace.jsonl"
def record(data):
 with trace.open("a",encoding="utf-8") as f:f.write(json.dumps(data)+"\n")
def spawn(cmd,**kwargs):
 if processes:assert processes[-1].poll() is not None
 p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(120)"],**kwargs)
 processes.append(p);record({"start":p.pid});return p
def health(port,key):
 return len(processes)>1
class Client:
 def write_text(self,messages):
  assert not any("Pierwszy tekst testowy" in row["content"] for row in messages)
  record({"completion":True})
  return "QA gotowa odpowiedź bez przerwanego kontekstu."
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,health=health,client=lambda p:Client(),logdir=root)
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
   def send(q):page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
   send("Napisz opis: Pierwszy tekst testowy.")
   expect(page.locator("#model-stop")).to_be_visible();expect(page.locator("#chat-progress")).to_contain_text("Wczytuję lokalny model")
   # Wait for the actual subprocess, not only the UI label.
   until=time.monotonic()+10
   while not (d/"trace.jsonl").exists() and time.monotonic()<until:time.sleep(.05)
   assert (d/"trace.jsonl").exists()
   page.screenshot(path=str(ROOT/"cold066-loading.png"))
   now=time.monotonic();page.locator("#model-stop").click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Odpowiedź przerwana.");expect(page.locator("#chat-send")).to_be_enabled()
   assert time.monotonic()-now<8, "cold cancel did not respond"
   page.screenshot(path=str(ROOT/"cold066-stopped.png"))
   send("Napisz opis: Drugi tekst testowy.")
   expect(page.locator("#chat-history .bubble").last).to_contain_text("QA gotowa odpowiedź");expect(page.locator("#chat-send")).to_be_enabled()
   page.screenshot(path=str(ROOT/"cold066-resumed.png"))
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "PROCESSES_STOPPED; PROFILE_UNCHANGED" in stdout,(stdout,stderr)
  entries=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
  assert len([e for e in entries if "start" in e])==2 and len([e for e in entries if "completion" in e])==1,entries
  print("PASS actual browser: cold startup cancel reaps real child, next request starts a new child, interrupted turn excluded, profile and file unchanged.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
