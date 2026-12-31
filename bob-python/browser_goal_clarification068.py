"""Actual local GUI; synthetic scope, no model/network, no file changes."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from goal_clarification_fixture068 import FILES,STEPS,SHA
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for name,content in FILES.items():(d/name).write_bytes(content)
 memory=d/"memory.sqlite"
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()", '--project',td,'--port','18092','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 def checkpoint():
  db=sqlite3.connect(memory)
  try:
   row=db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()
   return json.loads(row[0]) if row else None
  finally:db.close()
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   baseline=None
   for i,(q,e) in enumerate(STEPS):
    before=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled()
    cp=checkpoint()
    if i<2:assert cp is None
    if i==0:expect(last).to_contain_text("1. wymiary lokalnych siatek");expect(last).not_to_contain_text("SHA-256")
    if i==2:baseline=cp;assert cp["phase"]=="done" and cp["next"]==2
    if i in (3,4):assert cp==baseline
    if i==5:assert cp["phase"]=="done" and cp["next"]==1;baseline=cp
    if i==6:assert cp==baseline
    if i==7:baseline=cp
    if 8<=i<=11:assert cp==baseline
    if i==12:assert cp["phase"]=="done" and cp["next"]==2
    if i==8:expect(page.locator('#chat-history .bubble').nth(-2)).to_have_text("[Pominięto prywatny cel]")
    page.screenshot(path=str(ROOT/("clarification068-"+str(i)+".png")))
    print("PASS latest UI",i,e,flush=True)
   assert {n:(d/n).read_bytes() for n in FILES}==FILES
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS native browser goal clarification and hash, no premature reads or byte changes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
