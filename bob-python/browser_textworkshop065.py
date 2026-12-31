"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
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
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(text);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send('W tekscie zamien "Jan" na "Marek"',"Nie ma aktualnego tekstu","textworkshop065-no-context.png")
   original="Jan ma kota. Jan ma psa."
   send("Tekst do redakcji: "+original,original,"textworkshop065-original.png")
   send('W tekscie zamien "Jan" na "Marek"',"Fragment występuje więcej niż raz","textworkshop065-held.png")
   revised="Marek ma kota. Marek ma psa."
   send('W tekscie zamien wszedzie "Jan" na "Marek"',revised,"textworkshop065-revised.png")
   send('Dodaj na koncu tekstu "Koniec."',revised,"textworkshop065-append.png")
   send("Usun z tekstu akapit 2",revised,"textworkshop065-paragraph.png")
   assert send("Cofnij zmiane tekstu","Koniec.","textworkshop065-undo.png").inner_text().strip()==revised+"\n\nKoniec."
   assert send("Cofnij zmiane tekstu",revised,"textworkshop065-undo2.png").inner_text().strip()==revised
   assert send("Cofnij zmiane tekstu",original,"textworkshop065-undo3.png").inner_text().strip()==original
   assert not any((d/n).exists() for n in ("draft.txt","tekst.txt"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: explicit drafting, exact replacement after ambiguity, append/paragraph and undo chain without model or file creation")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
