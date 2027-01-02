"""Optional explicit host candidate workflow for flow_program070.
Feature off; no model tool, automatic effects or user-project writer.
Host must independently ground and confirm exact structured requirements.
"""
import hashlib,hmac,secrets,time,json
import goal_contract068 as c
import program_backend071 as program
from personal_memory import sensitive
from project_read import scrub
class Hold(ValueError):pass
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode()).hexdigest()
def latest(chat):return chat.db.execute("SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
class ProgramPilot070:
 def __init__(self,state,host_key=None,*,enabled=False,clock=time.monotonic):
  if type(enabled) is not bool:raise Hold("feature flag")
  self.state=state;self.chat=state.chat;self.enabled=enabled;self.clock=clock;self.pending=None;self.incarnation=secrets.token_hex(32)
  if enabled:
   if type(host_key) is not bytes or len(host_key)!=32:raise Hold("trusted host key required")
   self.key=host_key
   if getattr(self.chat,"_program_pilot070",None) is not None:raise Hold("already attached")
   self.chat._program_pilot070=self
 def require(self,event):
  if self.enabled is not True or event is not True:raise Hold("feature off or no host event")
 def cancel(self):self.pending=None
 def before_legacy_turn(self):
  self.cancel();self.incarnation=secrets.token_hex(32)
 def legacy(self,name,data):
  # Host wrapper for tests; actual integration can invoke before_legacy_turn()
  # through normal ChatAgent.send/clear, no replacement of existing actions.
  if self.enabled and name in ("chat_send","chat_clear"):self.before_legacy_turn()
  return self.state.action(name,data)
 def seal(self,row):
  raw=c.canonical(row);tag=hmac.new(self.key,b"BobAI/program-pilot070/1\0"+raw.encode(),hashlib.sha256).hexdigest()
  return c.canonical({"value":row,"mac":tag})
 def open(self,token):
  if not isinstance(token,str) or len(token)>3000:raise Hold("token")
  try:
   x=json.loads(token)
   if set(x)!={"value","mac"} or not hmac.compare_digest(self.seal(x["value"]),token):raise Hold("token proof")
   return x["value"]
  except (ValueError,TypeError,KeyError):raise Hold("token proof")
 def current(self,row,token,stage):
  if self.open(token)!=row or row["stage"]!=stage or row["project"]!=self.chat.project_key() or row["incarnation"]!=self.incarnation or row["epoch"]!=self.chat.pilot_owner_epoch070 or not 0<=int(self.clock()*1000)-row["issued"]<=30000:raise Hold("stale scope")
  r=latest(self.chat)
  if not r or r[0]!=row["turn"] or r[1]!="user" or sha(r[2])!=row["request_sha"]:raise Hold("stale turn")
 def prepare(self,text,advisory_goal,*,explicit_event=False,close_previous=None):
  self.require(explicit_event)
  if not isinstance(text,str) or not 1<=len(text)<=1000 or sensitive(text) or scrub(text)!=text:raise Hold("private request")
  goal=json.loads(c.canonical(advisory_goal));spec=program.g.compile_goal(goal)
  # This is an owned, local State transition. No model call or peer revoke
  # precedes the commit. Keep previous pending/incarnation on failure.
  if close_previous not in (None,"Plan programu został odrzucony. Nie zapisano źródeł i niczego nie uruchomiono.","Plan publiczny zakończono bez zapisu cytatów."):raise Hold("closure")
  if self.chat.db.in_transaction:raise Hold("uncommitted previous operation")
  old_epoch=self.chat.pilot_owner_epoch070;old_transport=self.chat.browser_epoch068
  incarnation=secrets.token_hex(32)
  try:
   with self.chat.db:
    self.chat.db.execute("BEGIN IMMEDIATE")
    if close_previous is not None:self.chat.add("assistant",close_previous,commit=False)
    mid=self.chat.add("user",text,commit=False);r=latest(self.chat)
    if r!=(mid,"user",text):raise Hold("new user row")
    row={"stage":"advisory","project":self.chat.project_key(),"incarnation":incarnation,"epoch":self.chat.pilot_owner_epoch070,"turn":mid,"request_sha":sha(text),"graph_sha":c.digest(goal),"issued":int(self.clock()*1000),"nonce":secrets.token_hex(16)}
    token=self.seal(row)
  except BaseException:
   self.chat.pilot_owner_epoch070=old_epoch;self.chat.browser_epoch068=old_transport
   raise
  self.incarnation=incarnation;self.pending=(row,goal,token,None)
  return {"status":"advisory_only","token":token,"graph":goal,"graph_sha":row["graph_sha"],"title":spec["title"],"source_created":False,"saved":False}
 def owned(self,token,stage):
  slot=self.pending
  if slot is None or type(token) is not str or slot[0]["stage"]!=stage or not hmac.compare_digest(token,slot[2]):raise Hold("stale callback")
  return slot
 def select(self,token,host_expected_goal,*,explicit_selection=False,cancelled=lambda:False,progress=lambda _:None):
  self.require(explicit_selection)
  owned=self.owned(token,"advisory")
  try:
   row,goal,exact,unused=owned
   self.current(row,token,"advisory")
   if token!=exact or unused is not None or host_expected_goal!=goal or c.digest(goal)!=row["graph_sha"] or cancelled():raise Hold("unconfirmed goal")
   steps=[{"id":"create","tool":"program_source070","args":{"graph_sha":row["graph_sha"]},"effect":"local_candidate"},{"id":"verify","tool":"program_verify070","args":{"graph_sha":row["graph_sha"]},"effect":"local_read"},{"id":"review","tool":"program_review070","args":{"graph_sha":row["graph_sha"]},"effect":"review_proposal"}]
   plan=c.build(row["request_sha"],row["project"],steps)
   def event(i,status):
    s=steps[i];progress({"id":s["id"],"tool":s["tool"],"attempt":1,"event":status,"goal_sha":row["request_sha"]})
    if cancelled() or self.pending is not owned:raise Hold("cancel or replaced")
    self.current(row,token,"advisory")
   event(0,"started");raw=program.source_archive(goal);a=program.anchor(raw,"source_ready");event(0,"verified")
   first=c.step_result(steps[0],"verified",{"source_sha":a["source_sha"],"saved":False,"executed":False},"Źródło programu przygotowane w pamięci.")
   event(1,"started")
   if program.source_goal(raw)!=goal or not program.valid_archive(raw,a):raise Hold("source proof")
   event(1,"verified");second=c.step_result(steps[1],"verified",{"source_sha":a["source_sha"],"graph_sha":row["graph_sha"],"saved":False,"executed":False},"Zweryfikowałem dokładne źródła i graf programu.")
   event(2,"started");third=c.step_result(steps[2],"awaiting_approval",{"source_sha":a["source_sha"],"saved":False,"executed":False},"Źródło gotowe do osobnego zatwierdzenia zapisu w rozmowie.")
   event(2,"awaiting_approval")
   review={**row,"stage":"review","source_sha":a["source_sha"],"plan_sha":plan["plan_sha"],"issued":int(self.clock()*1000),"nonce":secrets.token_hex(16)}
   rt=self.seal(review);self.pending=(review,goal,rt,raw)
   return {"status":"awaiting_approval","token":rt,"source_sha":a["source_sha"],"plan":plan,"steps":[first,second,third],"saved":False,"executed":False}
  except (ValueError,TypeError,KeyError,RecursionError):
   if self.pending is owned:self.cancel()
   raise Hold("candidate held")
 def keep(self,token,source_sha,*,explicit_keep=False):
  self.require(explicit_keep)
  owned=self.owned(token,"review")
  try:
   row,goal,exact,raw=owned
   self.current(row,token,"review")
   if exact!=token or raw is None or source_sha!=row["source_sha"] or sha(raw)!=source_sha or c.digest(goal)!=row["graph_sha"] or program.source_goal(raw)!=goal:raise Hold("changed source")
   a=program.anchor(raw,"source_ready")
   if self.pending is not owned:raise Hold("replaced review")
   self.cancel()
   # Actual ChatAgent storage primitives, existing media archive mechanism.
   # Ordinary UI/API must add exact kind allowlist separately; no generic writer.
   with self.chat.db:
    mid=self.chat.add("assistant",program.message(goal),archive=raw,commit=False,archive_only=True)
    self.chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(mid,c.canonical(a)))
    marker={"mid":mid,"project":row["project"],"source_sha":source_sha,"graph_sha":row["graph_sha"],"request_sha":row["request_sha"]}
    self.chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",("flow_program_receipt070_"+str(mid),self.seal(marker)))
    self.chat.db.execute("DELETE FROM chat_options WHERE substr(name,1,?)=? AND name NOT IN (SELECT ? || id FROM chat_messages)",(len("flow_program_receipt070_"),"flow_program_receipt070_","flow_program_receipt070_"))
   if self.saved_source(mid,explicit_event=True)!=raw:raise Hold("storage proof")
   return {"status":"source_ready","id":mid,"anchor":a,"history":self.chat.history(),"project_written":False,"executed":False}
  except (ValueError,TypeError,KeyError,RecursionError):
   if self.pending is owned:self.cancel()
   raise Hold("keep held")
 def saved_source(self,mid,*,explicit_event=False):
  self.require(explicit_event)
  if type(mid) is not int or mid<1:raise Hold("row")
  row=self.chat.db.execute("""SELECT a.detail,p.archive,p.png,p.url FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id JOIN chat_media p ON p.message_id=m.id WHERE m.id=? AND m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1) AND m.id IN (SELECT id FROM chat_messages ORDER BY id DESC LIMIT 40) AND typeof(p.archive)='blob' AND length(p.archive) BETWEEN 1 AND 65536""",(mid,)).fetchone()
  if not row or row[2] is not None or row[3] is not None:raise Hold("row")
  a=json.loads(row[0]);raw=row[1]
  if not program.valid_archive(raw,a) or a["build_state"]!="source_ready":raise Hold("source proof")
  proof=self.chat.db.execute("SELECT value FROM chat_options WHERE name=?",("flow_program_receipt070_"+str(mid),)).fetchone()
  if not proof:raise Hold("host receipt")
  marker=self.open(proof[0])
  if set(marker)!={"mid","project","source_sha","graph_sha","request_sha"} or marker["mid"]!=mid or marker["project"]!=self.chat.project_key() or marker["source_sha"]!=sha(raw) or marker["graph_sha"]!=c.digest(program.source_goal(raw)):raise Hold("host receipt scope")
  return raw
 def build_saved(self,mid,*,explicit_build=False):
  self.require(explicit_build)
  scope=(self.chat.project_key(),self.chat.pilot_owner_epoch070,self.incarnation)
  source=self.saved_source(mid,explicit_event=True)
  ready=program.toolchain_status(source)
  if scope!=(self.chat.project_key(),self.chat.pilot_owner_epoch070,self.incarnation) or source!=self.saved_source(mid,explicit_event=True):raise Hold("stale build")
  if not ready:return {"status":"source_ready","message":program.build_unavailable(source),"apk_ready":False}
  raw=program.build_archive(source);a=program.anchor(raw,"apk_ready",source)
  if program.verified_apk(raw,a) is None:raise Hold("build proof")
  if scope!=(self.chat.project_key(),self.chat.pilot_owner_epoch070,self.incarnation) or source!=self.saved_source(mid,explicit_event=True):raise Hold("stale build")
  # Separate explicit build, returned result; caller chooses delivery; never install.
  return {"status":"apk_ready","archive":raw,"anchor":a,"apk_ready":True,"installed":False,"device_tested":False}
