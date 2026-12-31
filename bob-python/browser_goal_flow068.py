"""Actual desktop UI prototype: goal, clarification, verified checkpoint, resume."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from goal_flow_fixture068 import FILES,STEPS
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
   prefix=None
   for i,(q,expected) in enumerate(STEPS):
    if i==8:(d/"Broken.png").write_bytes(FILES["Obraz.png"])
    if i==12:(d/"Broken.json").write_bytes(FILES["Config.json"])
    before=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2)
    last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(expected);expect(page.locator('#chat-send')).to_be_enabled()
    if i==4:expect(last).not_to_contain_text("PNG: 320")
    if i==5:expect(last).to_contain_text("b/duplicate.png");expect(last).to_contain_text("sub/unique.png")
    if i in (6,11):
     if i==11:expect(last).to_contain_text("wynik powtórzeń niepotwierdzony")
     row=checkpoint();assert row["phase"]=="blocked" and row["next"]==1;prefix=row["reports"][0]
    if i in (8,12):
     row=checkpoint();assert row["phase"]=="done" and row["next"]==2 and row["reports"][0]==prefix
    page.screenshot(path=str(ROOT/("goalflow068-"+str(i)+".png")))
   assert (d/"Broken.png").read_bytes()==FILES["Obraz.png"]
   assert (d/"Broken.json").read_bytes()==FILES["Config.json"]
   assert {n:(d/n).read_bytes() for n in FILES if n not in ("Broken.png","Broken.json")}=={n:b for n,b in FILES.items() if n not in ("Broken.png","Broken.json")}
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual goal workflow with verified prefix, retry and no data changes")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
