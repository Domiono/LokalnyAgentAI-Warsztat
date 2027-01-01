"""Cross-process authenticated local application API migration check (not UI)."""
import os,sys,subprocess,tempfile,sqlite3,contextlib,json,urllib.request
from urllib.parse import urlsplit
from pathlib import Path
from migration_fixture072 import *
ROOT=Path(os.environ.get("BOB_CURRENT_PYTHON",Path(__file__).parent)).resolve()
BASE=Path(os.environ["BOB_BASELINE_PYTHON"]).resolve()
VERSION=int(os.environ["BOB_BASELINE_VERSION"])
assert VERSION in BASELINES and BASE!=ROOT
script='import gui;gui.public_status=lambda:True;gui.main()'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();dbfile=d/'memory.sqlite'
 for name,raw in FILES.items():(project/name).write_bytes(raw)
 env={**os.environ,"HOME":td,"USERPROFILE":td,"LOCALAPPDATA":str(Path(td).resolve(strict=True)),"PYTHONDONTWRITEBYTECODE":"1"}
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
 def app(root,commands,before=None,goal_before=None,all_before=None):
  p=subprocess.Popen([sys.executable,'-c',script,'--project',str(project),'--port','18087','--memory',str(dbfile),'--no-browser','--photo-only'],cwd=root,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  try:
   line=p.stdout.readline().strip()
   if "adres: " not in line:raise RuntimeError("Application failed to open local API")
   u=urlsplit(line.split("adres: ",1)[1]);base=f"{u.scheme}://{u.netloc}";token=u.fragment
   assert u.hostname=="127.0.0.1" and token
   def call(action,data):
    r=urllib.request.Request(base+"/api/"+action,data=json.dumps(data).encode(),headers={"Content-Type":"application/json","X-Agent-Token":token,"Origin":base})
    with urllib.request.urlopen(r,timeout=45) as response:return json.load(response)
   if before is not None:assert snapshot()==before,"Original database changed on startup"
   if all_before is not None:
    live=all_options();assert all(live.get(k)==v for k,v in all_before.items()),"Original full options changed on startup"
   if goal_before is not None:assert goal_state()==goal_before,"Local goal checkpoint changed on startup"
   for q,expected in commands:
    result=call("chat_send",{"text":q})
    assert expected in result["answer"],(q,result["answer"])
    if VERSION==71 and commands==OWNER_VERIFY and q in FACT_REQUESTS:
     actual=snapshot();assert actual[1][-2][1:]==("user",q) and actual[1][-1][1]=="assistant"
     assert json.loads(dict(actual[2])[actual[1][-1][0]])==FACT_ANCHOR
    print("PASS API",q,flush=True)
   call("close",{})
   _,err=p.communicate(timeout=20);assert p.returncode==0
  finally:
   if p.poll() is None:p.terminate();p.wait(timeout=10)
 app(BASE,seed(VERSION));old=snapshot();assert len(old[1])==2*len(seed(VERSION))
 if VERSION==71:
  owner_before(json.loads(old[0]["personal_memory"]))
  assert old[1][-1][2]=="Masz na imię Iga." and not any(mid==old[1][-1][0] and json.loads(detail)==FACT_ANCHOR for mid,detail in old[2])
 if VERSION in (69,70,71):paired_proof(old[0]);prior_shape(old[0])
 old_all=all_options() if VERSION in (70,71) else None
 app(ROOT,verify(VERSION),old,all_before=old_all)
 new=snapshot();retained=preserved_tail(old[1],new[1],len(verify(VERSION)))
 ids={r[0] for r in retained};assert [r for r in new[2] if r[0] in ids]==[r for r in old[2] if r[0] in ids]
 if VERSION in (69,70,71):
  assert prior_shape(new[0])==prior_shape(old[0])
  assert goal_checkpoint(new[0])==goal_checkpoint(old[0])
  for k in EXTRA_KEYS:assert new[0][k]==old[0][k]
 assert {n:(project/n).read_bytes() for n in FILES}==FILES
 app(ROOT,((GOAL_REQUEST,GOAL_EXPECTED),),new)
 saved=goal_state();after_goal=snapshot()
 if VERSION in (69,70,71):assert prior_shape(after_goal[0])==prior_shape(old[0])
 app(ROOT,(("Wznow plan",GOAL_EXPECTED),),after_goal,goal_before=saved)
 final=snapshot()
 assert_after_goal(after_goal,final)
 if VERSION==71:
  before_owner=final;app(ROOT,OWNER_VERIFY,before_owner)
  after_owner=snapshot();owner_after(json.loads(after_owner[0]["personal_memory"]))
  assert all(after_owner[0][k]==before_owner[0][k] for k in before_owner[0] if k!="personal_memory")
  with contextlib.closing(sqlite3.connect(dbfile)) as db:
   current=db.execute("SELECT id,role,content FROM chat_messages WHERE id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1) ORDER BY id").fetchall()
   assert current and all(OLD_NOTE not in row[2] for row in current)
   assert json.loads(db.execute("SELECT detail FROM chat_anchors WHERE message_id=?",(after_owner[1][-1][0],)).fetchone()[0])==FACT_ANCHOR
  app(ROOT,(),after_owner,goal_before=saved)
  assert snapshot()==after_owner
  print("PASS exact retained 0.71 owner note, new provenance/correction and checkpoint/history across separate-process restart",flush=True)
 assert {n:(project/n).read_bytes() for n in FILES}==FILES and (project/GOAL_FILE).read_bytes()==GOAL_BYTES
 if VERSION in (70,71):print(f"PASS exact all {len(old_all)} old 0.{VERSION} option values on startup",flush=True)
 print("PASS 0.72 local goal checkpoint exact on separate-process restart; restored report",flush=True)
 print(f"PASS direct 0.{VERSION}->0.72 separate actual application processes, authenticated API and same SQLite. Not UI; no inference.",flush=True)
