"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from startup_triage_fixture064 import FILES,Q,FOLLOW,ADDED,PYQ,PYFILES
 files=FILES
 for name,content in files.items():(d/name).write_bytes(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send(Q,"startową: missing.tres","triage064-godot.png")
   for name,body in ADDED.items():(d/name).write_bytes(body)
   send(FOLLOW,"startową: missing_base.gd","triage064-follow.png")
   for name,body in PYFILES.items():(d/name).write_bytes(body)
   send(PYQ,"Nie potwierdziłem jednego punktu startowego","triage064-ambiguous.png")
   (d/"project.godot").unlink()
   send(PYQ,"zależności: yaml","triage064-python.png")
   assert all((d/name).read_bytes()==body for name,body in {**FILES,**ADDED,**PYFILES}.items() if name!="project.godot")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural startup triage selects project, rechecks new evidence and holds ambiguous roots")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
