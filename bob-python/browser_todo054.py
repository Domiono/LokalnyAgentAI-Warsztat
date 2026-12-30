"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={'a.py': '# TODO: no raw secret\nx="# FIXME: decoy"\n"""\n# TODO: triple decoy\n"""\nx=1 # FIXME: private detail\n# not TODO\n', 'b.gd': "## todo: private detail\nvar msg = '# TODO: hidden'\n", 'secret.py': '# TODO private file\n', 'ignore.txt': '# TODO unrelated\n'}
 for name,content in files.items():(d/name).write_text(content)
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   last=send("Pokaż TODO i FIXME w projekcie","TODO 2, FIXME 1","todo054-found.png")
   body=last.inner_text()
   for value in ("TODO — a.py:1","FIXME — a.py:6","TODO — b.gd:1","Sprawdzono 2"):assert value in body,body
   for value in ("raw secret","private detail","decoy","secret.py","ignore.txt","a.py:4"):assert value not in body,body
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: TODO/FIXME comment locations, quoted decoys and secrets excluded, project unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
