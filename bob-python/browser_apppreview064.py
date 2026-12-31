"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from local_app_preview_fixture064 import Q,FORM,ASK,MODIFIED
 FILES={}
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
   send(ASK,"Nie potwierdziłem programu","apppreview064-empty.png")
   last=send(Q,"Utworzyłem działający lokalnie kalkulator","apppreview064-created.png")
   raw=(d/"proba.html").read_bytes()
   page.locator('#chat-input').fill(ASK)
   with page.expect_response(lambda r:"/preview/" in r.url and r.status==200) as response:
    page.locator('#chat-send').click()
   assert response.value.body()==raw
   frame=page.frame_locator("iframe[title='Odizolowany podgląd programu']")
   expect(frame.locator("#field0")).to_be_visible()
   frame.locator("#field0").fill("100");frame.locator("#field1").fill("3");frame.locator("#calculate").click();expect(frame.locator("#result")).to_have_text("300")
   page.screenshot(path=str(ROOT/"apppreview064-calculator.png"))
   assert page.locator("iframe").get_attribute("sandbox")=="allow-scripts"
   page.get_by_role("button",name="Zamknij podgląd").click();expect(page.locator("iframe")).to_have_count(0)
   assert (d/"proba.html").read_bytes()==raw
   (d/"proba.html").write_bytes(MODIFIED)
   send(ASK,"Nie potwierdziłem programu","apppreview064-tamper.png");expect(page.locator("iframe")).to_have_count(0)
   last=send(FORM,"Utworzyłem lokalny formularz HTML","apppreview064-form-created.png")
   form=(d/"proba-form.html").read_bytes()
   with page.expect_response(lambda r:"/preview/" in r.url and r.status==200) as response:last.get_by_role("button",name="Otwórz podgląd programu").click()
   assert response.value.body()==form
   frame=page.frame_locator("iframe[title='Odizolowany podgląd programu']")
   frame.locator("#field0").fill("Próba");frame.locator("#add").click();expect(frame.locator("#status")).to_have_text("Liczba wpisów: 1");expect(frame.locator("#rows td").first).to_have_text("Próba")
   page.screenshot(path=str(ROOT/"apppreview064-form.png"))
   page.get_by_role("button",name="Zamknij podgląd").click()
   assert (d/"proba-form.html").read_bytes()==form
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: actual isolated in-chat calculator and form, exact served bytes, tamper held, no file changes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
