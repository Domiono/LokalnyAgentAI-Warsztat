"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from errorrepair_fixture060 import FILES,EXPECTED
 files=FILES
 for name,content in files.items():(d/name).write_bytes(content.encode())
 original={name:(d/name).read_bytes() for name in files}
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Zmień ten komunikat na „File missing”","Nie przygotowałem zmiany","errorrepair060-held.png")
   send("Znajdź komunikat błędu Brak pliku w projekcie","Znalezione miejsca komunikatu w kodzie: 4","errorrepair060-found.png")
   send("Pokaż miejsce 2","Wybrane miejsce 2, wiersz komunikatu 2","errorrepair060-location.png")
   send("Zmień ten komunikat na „File missing”","Przygotowałem zmianę komunikatu w b.py, wiersz 2","errorrepair060-proposal.png")
   assert original=={name:(d/name).read_bytes() for name in files}
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   assert (d/"b.py").read_bytes()==EXPECTED.encode()
   assert (d/"a.gd").read_bytes()==original["a.gd"] and (d/"c.py").read_bytes()==original["c.py"]
   page.screenshot(path=str(ROOT/"errorrepair060-saved.png"))
   assert (d/"b.py").read_bytes()==EXPECTED.encode()
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS actual Windows UI: contextual exact print literal proposal, real approval and byte equality, unrelated identical message and other files preserved")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
