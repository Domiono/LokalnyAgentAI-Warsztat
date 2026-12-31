"""Actual desktop UI for exact-context feedback and cross-context HOLD, no private data."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from read_adaptation_fixture068 import *
from read_feedback067 import load as validate_feedback
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for n,b in FILES.items():(d/n).write_bytes(b)
 memory=d/"memory.sqlite"
 def record():
  with closing(sqlite3.connect(memory)) as db:
   row=db.execute("SELECT value FROM chat_options WHERE name='read_feedback067'").fetchone()
   return row[0] if row else "{}"
 def latest():
  with closing(sqlite3.connect(memory)) as db:
   return db.execute("SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
 def start(browser):
  child=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()", '--project',td,'--port','18098','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=child.stdout.readline().strip().split("adres: ",1)[1]
  page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url)
  return child,page
 def close(child,page):
  page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");child.communicate(timeout=20);assert child.returncode==0;page.close()
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  child,page=start(browser);expect.set_options(timeout=60000);learned=None
  try:
   for i,(q,e,submitted) in enumerate(STEPS):
    if i==15:close(child,page);child,page=start(browser)
    before=page.locator("#chat-history .bubble").count();prior=latest();prior_id=prior[0][0] if prior else 0
    page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
    expect(page.locator("#chat-history .bubble")).to_have_count(min(before+2,40));last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(e);expect(page.locator("#chat-send")).to_be_enabled()
    expect(page.locator("#chat-history .bubble").nth(-2)).to_have_text(submitted)
    a=last.inner_text();current=latest()
    assert len(current)==2 and current[0][0]==prior_id+2 and current[1][0]==prior_id+1, current
    assert current[1][1:]==("user",submitted) and current[0][1]=="assistant" and e in current[0][2], current
    raw=record();validated=validate_feedback(raw)
    assert "sugeruję na podstawie podobnych" not in a
    if i in (12,15,17):assert "1. "+NORTH in a and "2. "+SOUTH in a
    if i==14:
     learned=raw;rows=validated;assert len(rows)==3 and all(len(v)==7 and v[6]=="ordered068" for v in rows.values());assert "magazynu" not in raw and "Poludnie.csv" not in raw and "Suma:" not in raw
    if i==14:assert sum(v[3]=="accept" and isinstance(v[5],str) for v in validated.values())==2 and sum(v[3]=="reject" and v[5] is None for v in validated.values())==1
    if i in (15,16,17):assert raw==learned
    if i==20:assert len(validated)==4 and sum(v[3]=="accept" and isinstance(v[5],str) for v in validated.values())==3
    if i in (22,23,34):assert json.loads(raw)=={}
    if i==30:assert "wcześniej potwierdzony wybór" not in a and "2. "+IMPORT in a
    if i==33:
     assert "wcześniej potwierdzony wybór" in a and "Pominąłem" not in a
     rows=json.loads(raw);assert len(rows)==2 and len({v[1] for v in rows.values()})==2 and all(v[6]=="ordered068" for v in rows.values())
    page.screenshot(path=str(ROOT/("adaptation068-"+str(i)+".png")));print("PASS latest UI",i,e,flush=True)
   assert {n:(d/n).read_bytes() for n in FILES}==FILES
   close(child,page)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
 print("PASS native desktop exact-context feedback; unseen promotion HOLD; restart and clear")
