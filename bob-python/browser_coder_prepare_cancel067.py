"""Actual GUI synthetic hardware/files with real child lifecycle and no actual model weights."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import subprocess,sys,os,json,hashlib,time
from pathlib import Path
from managed_engine import ManagedEngine
from model_profiles import PROFILES,ModelProfile
from agent import Workspace,Memory
import gui
root=Path(os.environ["BOB_QA_ROOT"]);project=root/"project";project.mkdir()
file=project/"example.py";original="def label(name):\n    return name.upper()\n";file.write_text(original)
exe=root/"test-cpu";model=root/PROFILES["bielik15"].filename;light=root/PROFILES["3"].filename
exe.write_bytes(b"fixture");model.write_bytes(b"bielik");light.write_bytes(b"coder")
p=PROFILES["3"];PROFILES["3"]=ModelProfile(p.label,p.filename,p.url,5,hashlib.sha256(b"coder").hexdigest())
processes=[];trace=root/"trace.jsonl";m=None
def record(data):
 with trace.open("a",encoding="utf-8") as f:f.write(json.dumps(data)+"\n")
def spawn(cmd,**kwargs):
 assert all(p.poll() is not None for p in processes)
 p=subprocess.Popen([sys.executable,"-c","import time;time.sleep(120)"],**kwargs)
 processes.append(p);record({"start":Path(cmd[cmd.index("-m")+1]).name,"cmd":[c for c in cmd if c in ("3072","128")]});return p
class Client:
 def write_text(self,messages,**kwargs):
  assert m.active.samefile(m.preferred) and os.environ["LOCAL_AGENT_MODEL_MODE"]=="bielik_chat_preview"
  return "QA gotowa odpowiedź rozmowy."
 def edit_file(self,path,original,task,lessons,error=""):
  assert m.active.samefile(light) and "LOCAL_AGENT_MODEL_MODE" not in os.environ
  assert path=="example.py" and original==file.read_text()
  record({"edit":path});return "def label(name):\n    return name.lower()\n"
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root)
original_verify=m._verify_coding_file
paused=False
def verify(profile,path,checkpoint):
 global paused
 n=0
 def checked():
  global paused
  nonlocal n
  checkpoint()
  n+=1
  if n==2 and not paused:
   paused=True;record({"hash_started":True})
   for _ in range(300):time.sleep(.1);checkpoint()
 return original_verify(profile,path,checked)
m._verify_coding_file=verify
try:
 gui.serve(gui.State(Workspace(project),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:
 m.stop()
 assert processes and all(p.poll() is not None for p in processes)
 assert file.read_text()==original and m.preferred.samefile(model) and light.read_bytes()==b"coder"
 print("PROCESSES_STOPPED; PROFILE_UNCHANGED; SOURCE_UNCHANGED",flush=True)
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
   ans=send("Napisz opis: Pierwszy tekst testowy.",1);expect(ans).to_contain_text("QA gotowa odpowiedź")
   task="Zmien plik example.py: funkcja label ma zwracac nazwe malymi literami. Zachowaj nazwe funkcji."
   page.locator("#chat-input").fill(task);page.locator("#chat-send").click()
   expect(page.locator("#model-stop")).to_have_text("Przerwij przygotowanie modelu");expect(page.locator("#model-stop")).to_be_visible()
   page.wait_for_timeout(600)
   assert any("hash_started" in e for e in (d/"trace.jsonl").read_text().splitlines())
   page.screenshot(path=str(ROOT/"coderprepare067-active.png"));page.locator("#model-stop").click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Nie uruchomiłem zadania")
   expect(page.locator("#chat-send")).to_be_enabled()
   assert (d/"project/example.py").read_text()=="def label(name):\n    return name.upper()\n"
   entries=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
   assert [e["start"] for e in entries if "start" in e]==["bielik-15b-chat.gguf"] and not any("edit" in e for e in entries)
   page.screenshot(path=str(ROOT/"coderprepare067-stopped.png"))
   ans=send(task,3);expect(ans).to_contain_text("Przygotowałem poprawkę")
   ans=send("Napisz opis: Drugi tekst testowy.",4);expect(ans).to_contain_text("QA gotowa odpowiedź")
   page.screenshot(path=str(ROOT/"coderprepare067-restored.png"))
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "SOURCE_UNCHANGED" in stdout,(stdout,stderr)
  entries=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
  starts=[e["start"] for e in entries if "start" in e]
  assert starts==["bielik-15b-chat.gguf","qwen-coder-3b.gguf","bielik-15b-chat.gguf"],entries
  assert sum("edit" in e for e in entries)==1
  print("PASS actual Windows UI: interrupted preparation inside synthetic delayed hash; no coder started nor proposal/write; next explicit coding succeeds and same profile restored")
 except BaseException:
  if (d/"trace.jsonl").exists():print((d/"trace.jsonl").read_text(),flush=True)
  if p.poll() is None:p.terminate()
  out,err=p.communicate(timeout=10);print(out,err,flush=True)
  raise
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
