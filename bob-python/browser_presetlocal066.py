"""Actual desktop chat: plain chair request, empty workspace, no model/repo."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from preset_local_fixture066 import Q,verify
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   page.locator('#chat-input').fill(Q);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last
   expect(last).to_contain_text("Utworzyłem rzeczywisty GLB lokalnie");expect(last).to_contain_text("Nie potrzebujesz GitHuba ani folderu projektu")
   expect(last.locator("img").first).to_be_visible()
   link=last.get_by_text("Zapisz pliki (ZIP)",exact=True);expect(link).to_be_visible()
   with page.expect_download() as downloaded:link.click()
   path=ROOT/"presetlocal066-chair.zip";downloaded.value.save_as(path);verify(path.read_bytes())
   expect(last.get_by_role("button",name="Zapisz szkic jako GLB")).to_be_visible()
   page.screenshot(path=str(ROOT/"presetlocal066-chair.png"))
   assert not list(d.glob("*.glb"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual local chair GLB, real archive, no model/repo/source project")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
