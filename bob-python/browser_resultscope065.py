"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from local_app_revision_fixture064 import CALC
 from absolute_model_fixture064 import Q,EXPECTED,verify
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
   send("Czy to jest sprawdzone?","Nie mam potwierdzonego wykonania narzędzia","resultscope065-none.png")
   send(CALC,"Utworzyłem działający lokalnie kalkulator HTML koszt.html","resultscope065-program.png")
   original=(d/"koszt.html").read_bytes()
   send("Czy to sprawdziles?","plik programu ma dokładnie wygenerowane wcześniej bajty","resultscope065-program-proof.png")
   assert (d/"koszt.html").read_bytes()==original
   (d/"koszt.html").write_bytes(b"edited")
   send("Czy to sprawdziles?","Nie potwierdziłem teraz bajtów poprzedniego programu","resultscope065-tamper.png")
   assert (d/"koszt.html").read_bytes()==b"edited"
   last=send(Q,EXPECTED,"resultscope065-model.png")
   with page.expect_download() as downloaded:last.get_by_text("Zapisz pliki (ZIP)",exact=True).click()
   path=ROOT/"resultscope065-actual.zip";downloaded.value.save_as(path);verify(path.read_bytes())
   send("Co dokladnie sprawdziles?","36 trójkątów) z poprawnie odczytaną strukturą","resultscope065-model-proof.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: evidence scope distinguishes unverified conversation, current verified app bytes and tamper; actual GLB checked independently and scope stated, no false runtime claim")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
