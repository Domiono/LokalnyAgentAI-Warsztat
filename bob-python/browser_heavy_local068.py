"""Actual desktop browser and material tool; real owned sleep child, not inference."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import subprocess,sys,os,json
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
 p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(120)"],**kwargs);children.append(p);record({"start":Path(cmd[cmd.index("-m")+1]).name});return p
class Client:
 def write_text(self,messages,**kwargs):
  assert m.active.samefile(m.preferred)
  return "QA gotowa odpowiedź rozmowy."
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root)
generate=material_jobs.generate
def gate(recipe,out):
 record({"resolution":recipe["resolution"],"released":m.proc is None,"child_exited":children[0].poll() is not None})
 return generate(recipe,out)
material_jobs.generate=gate
try:gui.serve(gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:
 m.stop()
 assert len(children)==2 and all(p.poll() is not None for p in children) and m.preferred.samefile(model)
 print("PROCESSES_STOPPED PROFILE_UNCHANGED",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920});page.goto(url);expect.set_options(timeout=120000)
   def send(q,i,answer):
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
    expect(page.locator("#chat-history .bubble")).to_have_count(i*2);expect(page.locator("#chat-send")).to_be_enabled();expect(page.locator("#chat-history .bubble").last).to_contain_text(answer)
   send("Napisz opis: Pierwszy tekst testowy.",1,"QA gotowa odpowiedź")
   send("Zrób materiał PBR drewna 256",2,"256×256");page.screenshot(path=str(ROOT/"heavylocal068-small.png"))
   send("Zrób materiał PBR drewna 1024",3,"1024×1024");page.screenshot(path=str(ROOT/"heavylocal068-large.png"))
   send("Napisz opis: Drugi tekst testowy.",4,"QA gotowa odpowiedź");page.screenshot(path=str(ROOT/"heavylocal068-restored.png"))
   entries=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
   assert entries==[{"start":"bielik-15b-chat.gguf"},{"resolution":256,"released":False,"child_exited":False},{"resolution":1024,"released":True,"child_exited":True},{"start":"bielik-15b-chat.gguf"}],entries
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "PROFILE_UNCHANGED" in stdout,(stdout,stderr)
  print(entries);print("PASS actual desktop browser PBR 256 retained real child, 1024 released it, same profile restarted; synthetic model.")
 except BaseException:
  if (d/"trace.jsonl").exists():print((d/"trace.jsonl").read_text(),flush=True)
  if p.poll() is None:p.terminate()
  out,err=p.communicate(timeout=10);print(out,err,flush=True);raise
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
