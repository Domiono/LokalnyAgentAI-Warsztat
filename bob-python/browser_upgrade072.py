"""Actual Chromium migration across separate app processes and the same SQLite."""
import os,sys,subprocess,tempfile,shutil,sqlite3,contextlib,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from migration_fixture072 import *
ROOT=Path(os.environ.get("BOB_CURRENT_PYTHON",Path(__file__).parent)).resolve()
BASE=Path(os.environ["BOB_BASELINE_PYTHON"]).resolve()
VERSION=int(os.environ["BOB_BASELINE_VERSION"])
assert VERSION in BASELINES and BASE!=ROOT
script='import gui;gui.public_status=lambda:True;gui.main()'
prefix=f'upgrade072-from{VERSION}'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();dbfile=d/'memory.sqlite'
 for name,raw in FILES.items():(project/name).write_bytes(raw)
 env={**os.environ,"HOME":td,"USERPROFILE":td,"LOCALAPPDATA":str(Path(td).resolve(strict=True)),"PYTHONDONTWRITEBYTECODE":"1"}
 def launch(root):
  p=subprocess.Popen([sys.executable,'-c',script,'--project',str(project),'--port','18087','--memory',str(dbfile),'--no-browser','--photo-only'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  line=p.stdout.readline().strip()
  if "adres: " not in line:
   p.terminate();_,log=p.communicate(timeout=10);raise RuntimeError("App launch failed: "+log[-2000:])
  return p,line.split("adres: ",1)[1]
 def close(page,p):
  page.locator("#tools-toggle").click();page.locator("#close").click()
  expect(page.locator("body")).to_contain_text("Agent zakończony");page.close();p.communicate(timeout=20);assert p.returncode==0
 def snapshot():
  with contextlib.closing(sqlite3.connect(dbfile)) as db:
   assert db.execute("PRAGMA quick_check").fetchone()==("ok",)
   opts=dict(db.execute("SELECT name,value FROM chat_options"))
   selected={k:opts[k] for k in keys(VERSION)}
   assert selected["assistant_name"]=="Orion" and "zielone kubki" in selected["personal_memory"]
   messages=db.execute("SELECT id,role,content FROM chat_messages ORDER BY id").fetchall()
   anchors=db.execute("SELECT message_id,detail FROM chat_anchors ORDER BY message_id").fetchall()
   return selected,messages,anchors
 def all_options():
  with contextlib.closing(sqlite3.connect(dbfile)) as db:
   return dict(db.execute("SELECT name,value FROM chat_options"))
 def goal_state():
  with contextlib.closing(sqlite3.connect(dbfile)) as db:
   return paired_proof(dict(db.execute("SELECT name,value FROM chat_options")))
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path=None if os.name=="nt" else shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
  expect.set_options(timeout=60000)
  def make(url):
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);return page
  def send(page,text,result):
   with contextlib.closing(sqlite3.connect(dbfile)) as db:
    before=db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages").fetchone()[0]
   page.locator('#chat-input').fill(text);expect(page.locator('#chat-input')).to_have_value(text);page.locator('#chat-send').click()
   last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result)
   expect(page.locator('#chat-send')).to_be_enabled();expect(last).to_contain_text(result)
   with contextlib.closing(sqlite3.connect(dbfile)) as db:
    row=db.execute("SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
    assert row and row[0]>before and row[1]=="assistant" and result in row[2],text

  p,url=launch(BASE)
  try:
   page=make(url)
   for q,expected in seed(VERSION):send(page,q,expected)
   page.screenshot(path=str(ROOT/(prefix+'-old.png')))
   close(page,p);old=snapshot();assert len(old[1])==2*len(seed(VERSION))
   if VERSION==71:
    owner_before(json.loads(old[0]["personal_memory"]))
    assert old[1][-1][2]=="Masz na imię Iga." and not any(mid==old[1][-1][0] and json.loads(detail)==FACT_ANCHOR for mid,detail in old[2])
   if VERSION in (69,70,71):paired_proof(old[0]);prior_shape(old[0])
   old_all=all_options() if VERSION in (70,71) else None
   p,url=launch(ROOT);page=make(url)
   expect(page.locator('#chat-history')).to_contain_text('zielone kubki')
   assert snapshot()==old,"Saved options, exact chat rows or source anchors changed on startup"
   if old_all is not None:
    live=all_options();assert all(live.get(k)==v for k,v in old_all.items()),"Original full options changed on startup"
   for q,expected in verify(VERSION):
    send(page,q,expected)
   newer=snapshot()
   # Reading saved math tests may update test-success observations; compare before any
   # new interaction above, and retain every original message/anchor after reads.
   retained=preserved_tail(old[1],newer[1],len(verify(VERSION)))
   ids={r[0] for r in retained};assert [r for r in newer[2] if r[0] in ids]==[r for r in old[2] if r[0] in ids]
   if VERSION in (69,70,71):
    assert prior_shape(newer[0])==prior_shape(old[0])
    assert goal_checkpoint(newer[0])==goal_checkpoint(old[0])
    for k in EXTRA_KEYS:assert newer[0][k]==old[0][k]
   assert {n:(project/n).read_bytes() for n in FILES}==FILES
   page.screenshot(path=str(ROOT/(prefix+'-new.png')))
   send(page,GOAL_REQUEST,GOAL_EXPECTED)
   goal_saved=goal_state();after_goal=snapshot()
   if VERSION in (69,70,71):assert prior_shape(after_goal[0])==prior_shape(old[0])
   close(page,p)
   p,url=launch(ROOT);page=make(url)
   assert snapshot()==after_goal and goal_state()==goal_saved,"Local checkpoint/history changed on restart"
   send(page,"Wznow plan",GOAL_EXPECTED)
   final=snapshot()
   assert_after_goal(after_goal,final)
   if VERSION==71:
    for q,expected in OWNER_VERIFY:
     send(page,q,expected)
     actual=snapshot();assert actual[1][-2][1:]==("user",q)
     if q in FACT_REQUESTS:assert json.loads(dict(actual[2])[actual[1][-1][0]])==FACT_ANCHOR
    owner_state=snapshot();owner_after(json.loads(owner_state[0]["personal_memory"]))
    assert all(owner_state[0][k]==final[0][k] for k in final[0] if k!="personal_memory")
    with contextlib.closing(sqlite3.connect(dbfile)) as db:
     current=db.execute("SELECT id,role,content FROM chat_messages WHERE id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1) ORDER BY id").fetchall()
     assert current and all(OLD_NOTE not in row[2] for row in current)
    close(page,p);p,url=launch(ROOT);page=make(url)
    assert snapshot()==owner_state and goal_state()==goal_saved
    expect(page.locator("#chat-history .bubble").last).to_contain_text("Masz na imię Lena.")
    print("PASS actual Chromium retained 0.71 owner note, current citation/correction and restart",flush=True)
   assert {n:(project/n).read_bytes() for n in FILES}==FILES and (project/GOAL_FILE).read_bytes()==GOAL_BYTES
   page.screenshot(path=str(ROOT/(prefix+'-goal-restored.png')))
   close(page,p)
   if VERSION in (70,71):print(f"PASS exact all {len(old_all)} old 0.{VERSION} option values on startup",flush=True)
   print("PASS actual Chromium local goal checkpoint exact on restart; restored report",flush=True)
   print(f"PASS actual Chromium direct 0.{VERSION}->0.72, original SQLite options/chat/anchors exact on startup; old data accessible, source bytes unchanged, current tools/catalog usable. No inference.",flush=True)
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
   browser.close()
