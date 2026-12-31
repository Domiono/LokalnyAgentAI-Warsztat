"""Actual desktop UI correction preserves verified checkpoint prefix across restart."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from goal_revision_fixture068 import FILES,STEPS,MUTATION
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for n,b in FILES.items():(d/n).write_bytes(b)
 memory=d/"memory.sqlite"
 def record(key):
  with closing(sqlite3.connect(memory)) as db:
   row=db.execute("SELECT value FROM chat_options WHERE name=?",(key,)).fetchone()
   return json.loads(row[0]) if row else None
 def start(browser):
  child=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()", '--project',td,'--port','18096','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=child.stdout.readline().strip().split("adres: ",1)[1]
  page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url)
  return child,page
 def close(child,page):
  page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");child.communicate(timeout=20);assert child.returncode==0;page.close()
 cpkey="local_goal_checkpoint068";scopekey="goal_flow_scope068";old=scope=new=None
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  child,page=start(browser);expect.set_options(timeout=60000)
  try:
   for i,(q,e) in enumerate(STEPS):
    if i==5:
     close(child,page);child,page=start(browser)
     (d/"Obraz2.png").write_bytes(MUTATION)
    if i==9:(d/"Obraz2.png").unlink()
    before=page.locator("#chat-history .bubble").count();page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
    expect(page.locator("#chat-history .bubble")).to_have_count(before+2);last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(e);expect(page.locator("#chat-send")).to_be_enabled()
    cp=record(cpkey);sc=record(scopekey)
    if i in (0,7):old=cp;scope=sc;assert old["phase"]=="blocked" and old["next"]==1
    if i in (1,2,3,4,8,9):assert cp==old and sc==scope
    if i==5:
     new=cp;assert new["reports"][0]==old["reports"][0] and new["id"]==old["id"] and new["attempts"]==old["attempts"]+1 and new["plan_sha"]!=old["plan_sha"]==scope["plan_sha068"] and sc["plan_sha068"]==new["plan_sha"]
     expect(last).to_contain_text("PNG: 96 × 48 pikseli");expect(last).to_contain_text("dotyczą wcześniejszego odczytu")
    if i==6:assert cp==new;expect(last).to_contain_text("z czasu wcześniejszego odczytu")
    page.screenshot(path=str(ROOT/("goalrevision068-"+str(i)+".png")));print("PASS latest UI",i,e,flush=True)
   assert {n:(d/n).read_bytes() for n in FILES if n!="Obraz2.png"}=={n:b for n,b in FILES.items() if n!="Obraz2.png"};assert not (d/"Obraz2.png").exists()
   close(child,page)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
 print("PASS native desktop exact partial-plan revision, retained prefix, fresh suffix, restart and stale hold")
