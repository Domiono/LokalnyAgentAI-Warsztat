"""HOLD: bridge actual authenticated read-only goal receipts to explicit local
candidate host capability, no effect dispatch in controller. Separate write-free
candidate review and chat-only keep. Host-supplied read/graph decomposition.
"""
import secrets,hashlib
import goal_contract068 as c
from auth070 import Auth
import controller070 as ctl,providers070 as providers
from program_adapters import safe_path
import artifact_bridge as b,flow_chat_pilot as pilot
class Hold(ValueError):pass
class Composite:
 def __init__(self,state,key,*,enabled=False,clock=None):
  kwargs={} if clock is None else {"clock":clock}
  self.pilot=pilot.Pilot(state,key,enabled=enabled,**kwargs);self.chat=state.chat
  self.auth=Auth(key,b"BobAI/composite-app070/1\0")
  self.store=ctl.Store(self.chat,Auth(key,b"BobAI/composite-read070/1\0"),key="composite_app_read070_HOLD")
  self.pending=None
 def cancel(self):
  self.pending=None;self.pilot.cancel_pending()
 def legacy(self,name,data):
  if name in ("chat_send","chat_clear"):self.cancel()
  return self.pilot.legacy(name,data)
 def begin(self,text,read_goal,criteria_goal,proposed_graph,*,explicit_event=False):
  self.pilot.require(explicit_event);self.cancel()
  # Read plan prepared by existing actual tool, not inferred permissions from graph.
  q=providers.prepare(self.chat,read_goal,criteria_goal)
  if q is None:raise Hold("unsupported read goal")
  read_plan,reg=q
  advisory=self.pilot.advisory(text,proposed_graph,explicit_pilot_event=True)
  scope={"project":self.chat.project_key(),"incarnation":self.pilot.host.incarnation,"epoch":self.chat.browser_epoch068,"goal_sha":hashlib.sha256(text.encode()).hexdigest(),"graph_sha":advisory["graph_sha"],"read_execution_sha":read_plan["execution_sha"],"nonce":secrets.token_hex(16)}
  token=self.auth.seal(scope)
  self.pending={"scope":scope,"token":token,"read":read_plan,"registry":reg,"advisory":advisory,"gate":None,"review":None}
  return {"status":"advisory_only","token":token,"read_plan":ctl.copy(read_plan),"candidate_graph":advisory["graph"],"graph_sha":advisory["graph_sha"]}
 def check(self,token):
  if not self.pending:raise Hold("no active goal")
  p=self.pending;s=p["scope"]
  if token!=p["token"] or self.auth.open(token)!=s or s["project"]!=self.chat.project_key() or s["incarnation"]!=self.pilot.host.incarnation or s["epoch"]!=self.chat.browser_epoch068 or s["read_execution_sha"]!=p["read"]["execution_sha"]:raise Hold("stale composite")
  return p
 def fresh(self,p):
  # Authenticated exact terminal receipt, independent fresh source identity.
  row=ctl.read_state(self.store.load(),p["read"],p["registry"],self.store.auth)
  if row["phase"]!="done" or any(s["status"]!="verified" for s in row["steps"]):raise Hold("read unverified")
  source=[];criteria=[]
  for step,record in zip(p["read"]["contract"]["steps"],row["steps"]):
   r=record["result"];e=r["evidence"]
   if step["tool"]=="inspect_receipt":
    if e.get("criterion_met") is not True:raise Hold("criterion failed")
    criteria.append(c.digest(r));continue
   rel=step["args"]["path"];path=safe_path(self.chat.s.w.root,rel)
   before=path.stat()
   if before.st_size>4*1024*1024:raise Hold("source cap")
   with path.open("rb") as h:raw=h.read(4*1024*1024+1)
   after=safe_path(self.chat.s.w.root,rel).stat()
   if len(raw)>4*1024*1024 or len(raw)!=before.st_size or (before.st_dev,before.st_ino,before.st_size,before.st_mtime_ns)!=(after.st_dev,after.st_ino,after.st_size,after.st_mtime_ns) or hashlib.sha256(raw).hexdigest()!=e.get("source_sha"):raise Hold("source stale")
   source.append({"path":rel,"source_sha":e["source_sha"],"receipt_sha":c.digest(r)})
  if not source or not criteria:raise Hold("missing prerequisite")
  return {"goal_sha":p["scope"]["goal_sha"],"graph_sha":p["scope"]["graph_sha"],"read_execution_sha":p["read"]["execution_sha"],"sources":source,"criteria_receipts":criteria}
 def read(self,token,*,explicit_selection=False,progress=lambda _:None,cancelled=lambda:False):
  self.pilot.require(explicit_selection)
  try:
   p=self.check(token)
   if p["gate"] is not None or cancelled():raise Hold("read replay or cancel")
   # No auto-resume of candidate prerequisite from older goal. Replace only terminal
   # authenticated store; paused state requires explicit fresh goal reset.
   raw=self.store.load()
   if raw is not None:
    old=self.store.auth.open(raw)
    if old.get("phase")!="done":
     # This is isolated named composite read state; clear only exact authenticated CAS.
     with self.store.db:
      done=self.store.db.execute("DELETE FROM chat_options WHERE name=? AND value=?",(self.store.key,raw)).rowcount
     if done!=1:raise Hold("checkpoint changed")
   row=ctl.run(p["read"],p["registry"],self.store,expected=p["read"],progress=lambda e:progress({**e,"phase":"read","goal_sha":p["scope"]["goal_sha"]}),cancelled=cancelled)
   if cancelled():raise Hold("cancel")
   self.check(token);gate=self.fresh(p);p["gate"]=self.auth.seal(gate)
   return {"status":"verified_read","receipt":gate,"read_steps":ctl.copy(row["steps"])}
  except (ValueError,TypeError,KeyError,OSError,RecursionError):self.cancel();raise Hold("read held")
 def confirm_gate(self,p):
  if not p["gate"] or self.auth.open(p["gate"])!=self.fresh(p):raise Hold("stale or absent gate")
 def create_candidate(self,token,expected_graph,*,explicit_selection=False,progress=lambda _:None,cancelled=lambda:False):
  self.pilot.require(explicit_selection)
  try:
   p=self.check(token);self.confirm_gate(p)
   if cancelled() or p["review"] is not None:raise Hold("candidate replay or cancel")
   r=self.pilot.select(p["advisory"]["token"],expected_graph,explicit_selection=True,progress=lambda e:progress({**e,"phase":"candidate","goal_sha":p["scope"]["goal_sha"]}),cancelled=cancelled)
   self.check(token);self.confirm_gate(p)
   if cancelled():raise Hold("cancel")
   p["review"]=ctl.copy(r)
   return {**r,"common_goal_sha":p["scope"]["goal_sha"],"prerequisite_receipt_sha":c.digest(self.auth.open(p["gate"]))}
  except (ValueError,TypeError,KeyError,OSError,RecursionError):self.cancel();raise Hold("candidate held")
 def keep(self,token,review_token,source_sha,*,explicit_keep=False):
  self.pilot.require(explicit_keep)
  try:
   p=self.check(token);self.confirm_gate(p)
   if not p["review"] or p["review"]["token"]!=review_token or p["review"]["source_sha"]!=source_sha:raise Hold("review scope")
   gate=self.auth.open(p["gate"]);result=self.pilot.keep(review_token,source_sha,explicit_keep_event=True)
   self.pending=None
   return {**result,"common_goal_sha":gate["goal_sha"],"prerequisite_receipt_sha":c.digest(gate)}
  except (ValueError,TypeError,KeyError,OSError,RecursionError):self.cancel();raise Hold("keep held")
