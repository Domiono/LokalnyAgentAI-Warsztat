"""Actual local GUI export, source-hash guard, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from silhouette_fixture060 import ring,diagonal
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=d/"Znak.png";raw=ring();p.write_bytes(raw)
 proc=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=proc.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   page.locator("#chat-input").fill("Wytłocz sylwetkę z pliku Znak.png szerokość 60 cm grubość 3 cm");page.locator("#chat-send").click()
   last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text("240 trójkątów")
   b=last.get_by_role("button",name="Zapisz sylwetkę jako GLB");expect(b).to_be_visible();b.click()
   a=last.get_by_role("link",name="Pobierz GLB sylwetki");expect(a).to_be_visible()
   page.screenshot(path=str(ROOT/"silhouette060-export.png"))
   with page.expect_download() as downloaded:a.click()
   f=ROOT/"silhouette060-model.glb";downloaded.value.save_as(f);subprocess.run([sys.executable,str(ROOT.parent/"qa-work"/"verify_silhouette060.py"),str(f)],check=True)
   assert p.read_bytes()==raw;p.write_bytes(diagonal());b.click();expect(last).to_contain_text("Źródło PNG zmieniło się")
   page.screenshot(path=str(ROOT/"silhouette060-held.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  proc.communicate(timeout=20);assert proc.returncode==0
  print("PASS actual desktop: silhouette GLB download, closed ring geometry, changed source held and original unchanged")
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
