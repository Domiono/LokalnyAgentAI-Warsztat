"""Actual desktop browser long history, source and binary result survive model-context projection."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
SERVER=r'''
import os,sys,json
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/"tests"))
from test_context_projection068 import seed
import gui
root=Path(os.environ["BOB_CONTEXT_QA"]);state,model,mid,png,archive=seed(root)
(root/"expected.png").write_bytes(png);(root/"expected.zip").write_bytes(archive)
gui.serve(state,no_browser=True)
assert len(model.payloads)==1
p=model.payloads[0]
assert any("Napisz opis: nastepne podsumowanie" in x["content"] for x in p)
assert "syntetyczny opis projektu i pomiary" not in str(p)
print("PROJECTED MODEL PAYLOAD",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_CONTEXT_QA":td}
 p=subprocess.Popen([sys.executable,"-c",SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={"width":480,"height":920},accept_downloads=True);page.goto(url);expect.set_options(timeout=60000)
   expect(page.locator("#chat-history .bubble")).to_have_count(39)
   row=page.locator("#chat-history .bubble").filter(has_text="Wynik materiału")
   expect(row.locator("img")).to_be_visible()
   page.locator("#chat-input").fill("Napisz opis: nastepne podsumowanie testowe.");page.locator("#chat-send").click()
   expect(page.locator("#chat-history .bubble")).to_have_count(40);expect(page.locator("#chat-history .bubble").last).to_contain_text("QA gotowe.");expect(page.locator("#chat-send")).to_be_enabled()
   with page.expect_download() as downloaded:row.get_by_text("Zapisz pliki (ZIP)").click()
   saved=d/"actual.zip";downloaded.value.save_as(str(saved));assert saved.read_bytes()==(d/"expected.zip").read_bytes()
   # Original preview remains exact, including filename/download bytes.
   with page.expect_download() as downloaded:row.get_by_text("Zapisz obraz (PNG)").click()
   saved=d/"actual.png";downloaded.value.save_as(str(saved));assert saved.read_bytes()==(d/"expected.png").read_bytes()
   page.screenshot(path=str(ROOT/"contextprojection068-after.png"))
   page.on("dialog",lambda x:x.accept());page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  out,err=p.communicate(timeout=20);assert p.returncode==0 and "PROJECTED MODEL PAYLOAD" in out,(out,err)
  print("PASS actual desktop browser: long history, model reply, exact prior PNG/ZIP downloaded after projection.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
