"""Actual Windows synthetic draft contradiction, user expectation retained and no writes."""
import os,sys,subprocess,tempfile,shutil,sqlite3,json
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from counterexample_fixture069 import *
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};m=d/'memory.sqlite';(d/'cost.py').write_bytes(OLD)
 def raw():
  with closing(sqlite3.connect(m)) as db:return db.execute("SELECT value FROM chat_options WHERE name='saved_math_cases059'").fetchone()[0]
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',td,'--port','18141','--memory',str(m),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,e):
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);expect(page.locator('#chat-input')).to_have_value(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-history .bubble').last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();assert (d/'cost.py').read_bytes()==OLD
   send(SAVE,'Zaliczone 0/3');before=raw();send(REPAIR,'po zmianie 3/3')
   expect(page.get_by_role('button',name='Zapisz poprawkę',exact=True)).to_be_visible()
   send(MATCHING,'Ta poprawka zalicza podany przykład');assert raw()==before
   send(REPEAT,'Nie odrzuciłem poprawki');assert raw()==before
   send(REJECT,'wcześniej 3/3, teraz 3/4')
   old=next(iter(json.loads(before).values()));new=next(iter(json.loads(raw()).values()));assert new[1]==old[1]+[['0','2','9']]
   send('Co czeka na zatwierdzenie?','Nie ma bieżących oczekujących propozycji')
   send(REPAIR,'Nie przygotowałem poprawki');expect(page.get_by_role('button',name='Zapisz poprawkę',exact=True)).to_have_count(0)
   page.screenshot(path=str(ROOT/'counterexample069.png'))
   page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');p.communicate(timeout=20);assert p.returncode==0;browser.close()
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
