"""Actual Windows chat UI, local synthetic model bytes; no model process."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script=r'''
import os,hashlib
from pathlib import Path
from dataclasses import replace
import gui
from managed_engine import ManagedEngine
from agent import Workspace,Memory
from model_profiles import PROFILES
root=Path(os.environ["BOB_QA_ROOT"])
gui.public_status=lambda:True
data=b"fixture model bytes";model=root/"bielik-15b-chat.gguf";model.write_bytes(data);(root/"llama-server.exe").write_bytes(b"fixture")
PROFILES["bielik15"]=replace(PROFILES["bielik15"],size=len(data),sha=hashlib.sha256(data).hexdigest())
m=ManagedEngine(root/"llama-server.exe",model,ram=lambda:5000000000,spawn=lambda *a,**k:(_ for _ in ()).throw(RuntimeError("QA refuses inference")))
try:gui.serve(gui.State(Workspace(root/"project"),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:m.stop()
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 files={"settings.json":b'{"x":1,"x":2}',"calc.py":b"def f():\n    return 3/0\n","crash.txt":b'Traceback (most recent call last):\n File "/tmp/test/calc.py", line 2\n'}
 for k,v in files.items():(project/k).write_bytes(v)
 env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,'-c',script],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble').last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name))
    assert {k:(project/k).read_bytes() for k in files}==files
   send("Sprawdź duplikaty kluczy w pliku settings.json","JSON: 1","diag052-json-keys.png")
   send("Sprawdź log błędu z pliku crash.txt","calc.py:2","diag052-trace.png")
   send("Sprawdź plik modelu","SHA-256 zgodna","diag052-model-ok.png")
   (d/"bielik-15b-chat.gguf").write_bytes(b"x"+b"fixture model bytes"[1:])
   send("Sprawdź plik modelu","SHA-256 nie zgadza","diag052-model-bad.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows browser: JSON duplicate keys, source location from traceback, streaming integrity positive and corruption; no inference or writes.",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
