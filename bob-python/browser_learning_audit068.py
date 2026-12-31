"""Actual desktop UI, isolated synthetic audit with one real QA-only reader fault."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
SCRIPT='''import gui,learning_audit068 as a
gui.public_status=lambda:True
real=a.evaluate;calls=0
def evaluate():
 global calls
 calls+=1
 if calls!=2:return real()
 original=a.lessons.baseline.observe
 try:
  a.lessons.baseline.observe=lambda w,plan: [] if plan[0][0]=='csv' else original(w,plan)
  return real()
 finally:a.lessons.baseline.observe=original
a.evaluate=evaluate
gui.main()
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td};sentinel=d/'private-marker.txt';sentinel.write_text('fixture only',encoding='utf-8');memory=d/'memory.sqlite'
 def start(browser):
  p=subprocess.Popen([sys.executable,'-c',SCRIPT,'--project',td,'--port','18095','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=p.stdout.readline().strip().split('adres: ',1)[1];page=browser.new_page(viewport={'width':480,'height':920});page.on('dialog',lambda x:x.accept());page.goto(url);return p,page
 def close(p,page):
  page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');p.communicate(timeout=20);assert p.returncode==0;page.close()
 def send(page,q,expected,label):
  before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click();expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
  last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(expected);expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text(q);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/label));return last.inner_text()
 def stored():
  with closing(sqlite3.connect(memory)) as db:
   assert not db.execute("SELECT 1 FROM chat_options WHERE name IN ('intent_corrections066','read_feedback067')").fetchall()
   raw=db.execute("SELECT value FROM chat_options WHERE name='learning_audit068'").fetchone()[0]
   assert 'Miejska' not in raw and 'Suma' not in raw and 'private-marker' not in raw;return json.loads(raw)
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else []);expect.set_options(timeout=60000);p,page=start(browser)
  try:
   send(page,'Pokaz ostatni test nauki','Nie mam zapisanego','learningaudit068-empty.png')
   send(page,'Sprawdz wlasna nauke','12/12','learningaudit068-real.png');assert stored()[0][2]==[1]*12
   a=send(page,'Sprawdz wlasna nauke','6/12','learningaudit068-fault.png');assert 'UWAGA — pogorszenie' in a and 'Nieudane: CSV: potwierdzenie lekcji' in a and 'HOLD' in a;assert stored()[0][2]==[0]+[-1]*5+[1]*6 and stored()[1][2]==[1]*12
   close(p,page);p,page=start(browser);assert send(page,'Pokaz ostatni test nauki','6/12','learningaudit068-restart.png')==a
   a=send(page,'Sprawdz wlasna nauke','12/12','learningaudit068-recovery.png');assert 'Poprzedni test tej samej wersji zestawu: 6/12' in a and 'UWAGA — pogorszenie' not in a;assert len(stored())==2 and sentinel.read_text(encoding='utf-8')=='fixture only'
   send(page,'Usun wyniki testu nauki','Usunąłem tylko oceny','learningaudit068-clear.png');send(page,'Pokaz ostatni test nauki','Nie mam zapisanego','learningaudit068-cleared.png');close(p,page)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
 print('PASS native Windows: actual isolated learning, real injected reader regression, durable assessment, recovery and no user lessons')
