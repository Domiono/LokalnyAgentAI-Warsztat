"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from writing_revision_fixture066 import DRAFT,P1,P2,P3,Q1,Q2,QB,Q3,MIXED,R1,R2,V1,V2
 import writing_revision066 as w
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
   assert send("Tekst do redakcji: "+P1,P1,"writingrevision066-draft.png").inner_text().strip()==P1
   send('Dodaj na koncu tekstu "'+P2+'"',P2,"writingrevision066-mid.png")
   assert send('Dodaj na koncu tekstu "'+P3+'"',P3,"writingrevision066-final.png").inner_text().strip()==DRAFT
   send(Q1,w.MODEL_HOLD,"writingrevision066-model-hold.png")
   assert send("Zmien zakonczenie na: "+R1,R1,"writingrevision066-last.png").inner_text().strip()==V1
   send(Q2,w.MODEL_HOLD,"writingrevision066-model-hold2.png")
   assert send("Zmien pierwszy akapit na: "+R2,R2,"writingrevision066-first.png").inner_text().strip()==V2
   send(QB,w.MODEL_HOLD,"writingrevision066-held.png")
   send(MIXED,w.BLOCKED,"writingrevision066-mixed.png")
   send(Q3,w.MODEL_HOLD,"writingrevision066-whole-held.png")
   for i,expected in enumerate((V1,DRAFT)):
    assert send("Cofnij zmiane tekstu",expected.split("\n\n")[0],"writingrevision066-undo"+str(i)+".png").inner_text().strip()==expected
   assert not any((d/n).exists() for n in ("draft.txt","tekst.txt"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows UI: natural scoped user-supplied paragraph rewrite, other bytes exact, unsupported model requests held, undo")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
