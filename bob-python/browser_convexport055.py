"""Actual Chromium chat: network boundary mocked; no inference."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name,absent=None):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    if absent:assert absent not in last.inner_text(),last.inner_text()
    page.screenshot(path=str(ROOT/name))
    return last
   send("Zapamiętaj że stary znacznik testowy","Zapamiętałem","convexport055-before.png")
   send("Usuń zapamiętane informacje","Usunąłem zapamiętane informacje","convexport055-reset.png")
   send("Jak masz na imię?","Bob","convexport055-chat.png")
   last=send("Zapisz rozmowę jako TXT","Przygotowałem lokalny tekst rozmowy","convexport055-link.png")
   with page.expect_download() as downloading:last.get_by_text("Zapisz rozmowę (TXT)").click()
   pth=d/"result.txt";downloading.value.save_as(pth)
   data=pth.read_bytes();s=data.decode("utf-8")
   assert "Ty: Jak masz na imię?" in s and "Bob:" in s and "Bob AI" in s
   assert "stary znacznik testowy" not in s and "Ty: Zapisz rozmowę" not in s
   page.goto(url);expect(page.get_by_text("Zapisz rozmowę (TXT)").last).to_be_visible()
   page.screenshot(path=str(ROOT/"convexport055-reload.png"))
   (ROOT/"convexport055-result.txt").write_bytes(data)
   send("Usuń zapamiętane informacje","Usunąłem zapamiętane informacje","convexport055-second-reset.png")
   expect(page.get_by_text("Zapisz rozmowę (TXT)",exact=True)).to_have_count(0)
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: downloaded local UTF-8 conversation TXT, current context only, prior content absent, reload and subsequent reset verified",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
