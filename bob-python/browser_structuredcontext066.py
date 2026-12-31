"""Real local GUI/browser with managed process and synthetic protocol endpoint."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import os,sys,subprocess
from pathlib import Path
import gui
from managed_engine import ManagedEngine
from agent import Workspace,Memory
root=Path(os.environ["BOB_QA_ROOT"]);trace=root/"trace.jsonl"
source='def greet():\n    return "stary"\n'
contents={"large.py":"# QA_LARGE_SOURCE\n"+source, "partial.py":"# QA_PARTIAL_SOURCE\n"+source,"normal.py":source}
for name,body in contents.items():(root/name).write_text(body,encoding="utf-8")
for name in ("llama-server.exe","qwen3-4b-code.gguf"):(root/name).write_bytes(b"synthetic fixture")
def spawn(cmd,**kwargs):return subprocess.Popen([sys.executable,str(Path.cwd()/"qa_structured_engine066.py"),*cmd[1:]],env={**os.environ,"BOB_QA_TRACE":str(trace)},**kwargs)
m=ManagedEngine(root/"llama-server.exe",root/"qwen3-4b-code.gguf",ram=lambda:8*1024**3,spawn=spawn,logdir=root)
try:
 state=gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),m)
 gui.serve(state,no_browser=True)
 assert all((root/name).read_text(encoding="utf-8")==body for name,body in contents.items())
 print("SOURCE_UNCHANGED",flush=True)
finally:m.stop()
'''
def check_trace(root,marker,expected_completion):
 rows=[json.loads(line) for line in (root/"trace.jsonl").read_text().splitlines()]
 tagged=[r for r in rows if marker in json.dumps(r["body"])]
 assert any(r["path"]=="/apply-template" for r in tagged) and any(r["path"]=="/tokenize" for r in tagged)
 assert any(r["path"]=="/v1/chat/completions" for r in tagged)==expected_completion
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
   ans=send("Popraw large.py: zmień tekst powitania na nowy.",1);expect(ans).to_contain_text("Nie wysłałem uciętego kodu.");check_trace(d,"QA_LARGE_SOURCE",False)
   page.screenshot(path=str(ROOT/"structured066-limit.png"))
   ans=send("Popraw partial.py: zmień tekst powitania na nowy.",2);expect(ans).to_contain_text("Nie przyjmuję niepełnego wyniku.");check_trace(d,"QA_PARTIAL_SOURCE",True)
   page.screenshot(path=str(ROOT/"structured066-partial.png"))
   ans=send("Popraw normal.py: zmień tekst powitania na nowy.",3);expect(ans).to_contain_text("Przygotowałem poprawkę w normal.py")
   page.screenshot(path=str(ROOT/"structured066-recovery.png"))
   page.on("dialog",lambda dialog:dialog.accept());page.locator("#tools-toggle").click();page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  stdout,stderr=p.communicate(timeout=20);assert p.returncode==0 and "SOURCE_UNCHANGED" in stdout,(stdout,stderr)
  print("PASS real browser and managed process: oversized input stopped before generation; valid incomplete JSON refused; next complete patch reviewable; source files unchanged.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
