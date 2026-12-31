"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from readonly_follow_fixture065 import FILES,H,B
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
   send("A plik b.csv?","Najpierw wykonaj jedno sprawdzenie","readonlyfollow065-no-prior.png")
   send("Podsumuj kolumne cena w pliku a.csv","Suma: 30","readonlyfollow065-start.png")
   send("A w pliku b.csv?","Suma: 5","readonlyfollow065-next.png")
   send("A kolumna netto?","Suma: 3","readonlyfollow065-column.png")
   send("A plik a.csv?","Suma: 25","readonlyfollow065-chain.png")
   send(H,"Zgodna z podaną sumą","readonlyfollow065-hash.png")
   last=send("A plik b.csv?",B,"readonlyfollow065-hashnew.png")
   assert "podaną sumą" not in last.inner_text()
   send("A plik ../a.csv?","Nie potwierdziłem nowego odczytu","readonlyfollow065-held.png")
   assert {n:(d/n).read_bytes() for n in files}==original
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: short contextual file and column follow-ups chain verified exact totals and hashes; prior hash expectation not reused; no prior/path traversal held, originals unchanged")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
