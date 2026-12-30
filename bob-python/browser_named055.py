"""Actual Chromium chat: network boundary mocked; no inference."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script='import gui,public_web\ngui.public_status=lambda:True\ncalls=[]\ndef read(u):\n calls.append(u)\n assert len(calls)<=2 and u==[\'https://example.org/catalog\',\'https://example.org/contact\'][len(calls)-1],u\n return public_web.extract((\'<title>Catalog</title><a href="/prices">Cennik sprzetu</a><a href="/delivery">Cennik transportu</a><a href="/contact">Kontakt</a><a href="https://other.example.net/contact">Kontakt</a>\' if len(calls)==1 else \'<title>Kontakt</title><p>Kontakt biura testowego jest dostępny w dni robocze.</p>\').encode(),u)\npublic_web.read_url=read;gui.main()\nassert calls==[\'https://example.org/catalog\',\'https://example.org/contact\'],calls\n'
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
   send("Otwórz https://example.org/catalog","Odczytałem publiczną stronę","named055-read.png")
   page.goto(url)
   last=send("Otwórz link Cennik","Znalazłem kilka pasujących linków","named055-held.png")
   body=last.inner_text();assert "1. Cennik sprzetu" in body and "2. Cennik transportu" in body,body
   send("Otwórz link nieznane","Nie znalazłem nazwy linku","named055-absent.png")
   last=send("Otwórz link Kontakt","Odczytałem publiczną stronę: https://example.org/contact","named055-opened.png")
   assert "Kontakt biura testowego" in last.inner_text()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: named saved link selection after reload, ambiguous/missing held, exact contact opened, two fixture reads",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
