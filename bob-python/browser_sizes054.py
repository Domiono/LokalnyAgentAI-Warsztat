"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 files={"a.py":b"xx","mesh.glb":b"0"*500000,"texture.png":b"0"*200000,"secret.glb":b"0"*1000000,"ignore.zip":b"0"*1000000}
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
   last=send("Które pliki w projekcie są największe?","Rozmiary na dysku: 3 plików, razem 700002 B","sizes054-report.png")
   body=last.inner_text();assert "mesh.glb — 500000 B" in body and "texture.png — 200000 B" in body and "a.py — 2 B" in body and "nie zużycie RAM ani VRAM" in body,body
   assert body.index("mesh.glb")<body.index("texture.png")<body.index("a.py")
   assert "secret.glb" not in body and "ignore.zip" not in body
   assert original=={name:(d/name).read_bytes() for name in files}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: project metadata size audit ranks binary assets above raw-file limit, excluded files omitted, original bytes unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
