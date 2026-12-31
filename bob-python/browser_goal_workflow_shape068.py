"""Actual desktop UI, verified type-role transfer, new observations, restart."""
import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from goal_workflow_shape_fixture068 import FILES,STEPS,MUTATION
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);env={**os.environ,"HOME":td,"USERPROFILE":td}
 for n,b in FILES.items():(d/n).write_bytes(b)
 memory=d/"memory.sqlite"
 def record(key):
  with closing(sqlite3.connect(memory)) as db:
   row=db.execute("SELECT value FROM chat_options WHERE name=?",(key,)).fetchone()
   return row[0] if row else None
 def start(browser):
  child=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()", '--project',td,'--port','18095','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  url=child.stdout.readline().strip().split("adres: ",1)[1]
  page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda x:x.accept());page.goto(url)
  return child,page
 def close(child,page):
  page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");child.communicate(timeout=20);assert child.returncode==0;page.close()
 key="goal_workflow_shape068";cpkey="local_goal_checkpoint068";learned=cp=None
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  child,page=start(browser);expect.set_options(timeout=60000)
  try:
   for i,(q,e) in enumerate(STEPS):
    if i==2:close(child,page);child,page=start(browser)
    if i==5:(d/"Inne.json").write_bytes(MUTATION)
    before=page.locator("#chat-history .bubble").count();page.locator("#chat-input").fill(q);page.locator("#chat-send").click()
    expect(page.locator("#chat-history .bubble")).to_have_count(before+2);last=page.locator("#chat-history .bubble").last;expect(last).to_contain_text(e);expect(page.locator("#chat-send")).to_be_enabled()
    raw=record(key);cur=record(cpkey)
    if i==0:assert raw is None;cp=cur
    if i==1:
     learned=raw;assert learned and "Dane.csv" not in learned and "Config.json" not in learned;assert json.loads(learned)["rows"][0]["types"]==[".csv",".json"] and json.loads(learned)["rows"][0]["steps"]==[[0,"csvstructure"],[1,"json"]]
    if i in (1,2,3,4):assert cp==cur and raw==learned
    if i==5:
     cp=cur;expect(last).to_contain_text("Powtórzone klucze w tych samych obiektach JSON: 3");expect(last).to_contain_text("Nowe.csv");expect(last).not_to_contain_text("Dane.csv")
    if i==6:assert cur==cp;expect(last).to_contain_text("z czasu wcześniejszego odczytu")
    if i==8:learned=raw;assert json.loads(learned)["rows"][0]["mode"]=="dimensions" and json.loads(learned)["rows"][0]["steps"]==[[0,"png"],[1,"glb"]];cp=cur
    if i==9:assert cur==cp;expect(last).not_to_contain_text("metadane GLB")
    if i==10:expect(last).not_to_contain_text("metadane GLB")
    if i>=11:assert json.loads(raw)["rows"]==[]
    page.screenshot(path=str(ROOT/("workflowshape068-"+str(i)+".png")));print("PASS latest UI",i,e,flush=True)
   assert {n:(d/n).read_bytes() for n in FILES}=={**FILES,"Inne.json":MUTATION}
   close(child,page)
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=10)
   browser.close()
 print("PASS learned type-role workflow, fresh new inputs, no automatic read, restart and erase")
