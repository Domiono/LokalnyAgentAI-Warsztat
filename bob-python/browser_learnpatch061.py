"""Actual narrow Chromium chat, explicit project range, no model."""
import os,sys,subprocess,tempfile,shutil,base64,struct
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
script="import gui;gui.public_status=lambda:True;gui.main()"
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 from assetrepair_fixture061 import FILES,EXPECTED,SCRIPT
 for name,content in FILES.items():
  f=d/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(content)
 p=subprocess.Popen([sys.executable,'-c',script,'--project',td,'--port','18081','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name));return last
   send("Zapamiętaj ostatnią poprawkę jako doświadczenie","Nie zapisałem doświadczenia","learnpatch061-none.png")
   send("Napraw brakujący zasób w skrypcie controller.gd","res://old/icon.png → res://textures/icon.png","learnpatch061-proposal.png")
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click()
   expect(page.locator("#chat-history .bubble").last).to_contain_text("Ponownie odczytałem plik")
   target=d/"controller.gd";assert target.read_bytes()==EXPECTED
   target.write_bytes(EXPECTED+b"# changed\n")
   send("Zapamiętaj ostatnią poprawkę jako doświadczenie","Nie zapisałem doświadczenia","learnpatch061-stale.png")
   target.write_bytes(EXPECTED)
   send("Zapamiętaj ostatnią poprawkę jako doświadczenie","Zapisałem lokalne doświadczenie","learnpatch061-saved.png")
   send("Zapamiętaj ostatnią poprawkę jako doświadczenie","To sprawdzone doświadczenie jest już zapisane","learnpatch061-duplicate.png")
   send("Pokaż sprawdzone rozwiązania dla Godot","Godot: brakujący zasób","learnpatch061-recall.png")
   send("Pokaż dowód rozwiązania 1","Nie uruchomiono Godot","learnpatch061-proof.png")
   import sqlite3,json,contextlib
   with contextlib.closing(sqlite3.connect(d/"memory.sqlite")) as db:
    rows=db.execute("SELECT task,lesson,evidence FROM lessons").fetchall()
    assert len(rows)==1 and "controller.gd" not in " ".join(rows[0]) and "icon.png" not in " ".join(rows[0])
    assert json.loads(rows[0][2])["source"]=="Verified Godot resource edit"
    (ROOT/"learnpatch061-lesson.json").write_text(json.dumps(rows,ensure_ascii=False),encoding="utf-8")
   assert target.read_bytes()==EXPECTED
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: verified generic local lesson, stale held, no private paths, no duplication, recall and evidence explanation")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
