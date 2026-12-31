"""Actual desktop UI prototype: goal, clarification, verified checkpoint, resume."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from goal_conclusion_fixture068 import FILES,STEPS,MUTATIONS
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for name,content in FILES.items():
  target=d/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(content)
 memory=d/"memory.sqlite"
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()", '--project',td,'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 def checkpoint():
  db=sqlite3.connect(memory)
  try:return json.loads(db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()[0])
  finally:db.close()
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   prefix=None;saved=None
   for i,(q,expected) in enumerate(STEPS):
    for name,body in MUTATIONS.get(i,{}).items():
     target=d/name
     if body is None:target.unlink()
     else:target.write_bytes(body)
    before=page.locator('#chat-history .bubble').count();page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(expected);expect(page.locator('#chat-send')).to_be_enabled()
    if i in (0,3,5):saved=checkpoint()
    if i in (1,2,4,6):expect(last).to_contain_text("Nie czytałem ponownie plików");assert saved==checkpoint()
    if i in (1,2):expect(last).to_contain_text("nie sprawdzałem poprawności wartości");assert last.inner_text().index("Config.json")<last.inner_text().index("Dane.csv")
    if i==4:expect(last).to_contain_text("320 × 200");expect(last).to_contain_text("próbki na granicy zakresu: 2")
    if i==6:expect(last).to_contain_text("ryzykowne ścieżki 1");expect(last).not_to_contain_text("potwierdzone wymiary prymitywów")
    page.screenshot(path=str(ROOT/("goalconclusion068-"+str(i)+".png")))
   assert {n:(d/n).read_bytes() for n in FILES}==FILES
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows historical conclusions: prioritized real warnings and explicit limits")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
