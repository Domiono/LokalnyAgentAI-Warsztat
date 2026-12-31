"""Optional Python chat host workflow, HOLD. Feature-off default. No production route.
Ordinary State actions delegate unchanged; explicit host UI methods only.
"""
import time,secrets
import goal_contract068 as c
from auth070 import Auth
import controller070 as ctl
import flow_app as f,artifact_bridge as b,candidate_adapter as candidate
from personal_memory import sensitive
from project_read import scrub
class Hold(ValueError):pass
class Pilot:
 def __init__(self,state,key,*,enabled=False,clock=time.monotonic):
  if type(enabled) is not bool:raise Hold("feature flag")
  self.state=state;self.chat=state.chat;self.enabled=enabled;self.clock=clock
  self.host=b.Host(key,clock);self.auth=Auth(key,b"BobAI/flow-chat-pilot070/1\0")
  self.engine=candidate.Candidate(self.chat,self.host,clock);self.pending=None;self.review=None
 def require(self,event):
  if self.enabled is not True or event is not True:raise Hold("feature disabled or no explicit host event")
 def cancel_pending(self):
  self.engine.cancel();self.pending=None;self.review=None;self.host.cancel()
 def legacy(self,name,data):
  # No hijack of ordinary chat or old tools. Scope-changing legacy calls
  # revoke pending operations; original return values remain unchanged.
  if self.enabled and name in ("chat_send","chat_clear"):
   self.cancel_pending()
   before=self.chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
   try:return self.state.action(name,data)
   finally:
    after=self.chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
    if name=="chat_clear" or after!=before:self.host.rotate()
  return self.state.action(name,data)
 def advisory(self,text,proposed_graph,*,explicit_pilot_event=False):
  self.require(explicit_pilot_event);self.cancel_pending()
  if not isinstance(text,str) or not 1<=len(text)<=1000 or sensitive(text) or scrub(text)!=text:raise Hold("private or invalid request")
  # Advisory is schema validation only, not inferred semantic permission.
  graph=ctl.copy(proposed_graph);spec=f.compile_goal(graph)
  self.chat.add("user",text)
  row=b.latest(self.chat)
  scope={"stage":"advisory","project":self.chat.project_key(),"incarnation":self.host.incarnation,"epoch":self.chat.browser_epoch068,"turn":row[0],"request_sha":f.sha(text.encode()),"graph_sha":c.digest(graph),"issued_ms":int(self.clock()*1000),"nonce":secrets.token_hex(16)}
  token=self.auth.seal(scope)
  self.pending=(scope,graph,text,token)
  # Expose only checked graph summary and exact candidate digest to host review.
  return {"status":"advisory_only","token":token,"graph_sha":scope["graph_sha"],"title":spec["title"],"inputs":[{"id":n["id"],"label":n["label"],"min":n["min"],"max":n["max"],"integer":n["integer"]} for n in spec["nodes"] if n["op"]=="number"],"outputs":spec["outputs"],"graph":ctl.copy(graph),"source_created":False,"saved":False}
 def current(self,scope,token,expected_stage):
  if self.auth.open(token)!=scope or scope["stage"]!=expected_stage or scope["project"]!=self.chat.project_key() or scope["incarnation"]!=self.host.incarnation or scope["epoch"]!=self.chat.browser_epoch068 or not 0<=int(self.clock()*1000)-scope["issued_ms"]<=30000:raise Hold("scope")
  row=b.latest(self.chat)
  if not row or row[0]!=scope["turn"] or row[1]!="user" or f.sha(row[2].encode())!=scope["request_sha"]:raise Hold("turn")
 def select(self,token,host_expected_graph,*,explicit_selection=False,cancelled=lambda:False,progress=lambda _:None):
  self.require(explicit_selection)
  try:
   if not self.pending:raise Hold("no advisory")
   scope,g,text,exact=self.pending
   self.current(scope,token,"advisory")
   if token!=exact or c.digest(g)!=scope["graph_sha"] or host_expected_graph!=g:raise Hold("independent goal confirmation")
   self.pending=None
   approval,plan,reg=self.engine.prepare(text,host_expected_graph,g,explicit_host_approval=True)
   if ctl.valid_plan(plan,reg,plan):raise Hold("read-only controller unexpectedly allows effect")
   def event(i,kind):
    step=plan["contract"]["steps"][i];progress({"id":step["id"],"tool":step["tool"],"attempt":1,"event":kind})
   event(0,"started");r1=self.engine.stage(approval,plan,cancelled);event(0,"verified")
   event(1,"started");r2=self.engine.verify(approval,plan,r1,cancelled);event(1,"verified")
   event(2,"started");raw,r,r3=self.engine.review(approval,plan,r2,cancelled);event(2,"awaiting_approval")
   self.current(scope,token,"advisory")
   if cancelled():raise Hold("cancel")
   rs={**scope,"stage":"review","source_sha":r["source_sha"],"receipt_sha":c.digest(r),"execution_sha":plan["execution_sha"],"issued_ms":int(self.clock()*1000),"nonce":secrets.token_hex(16)}
   rt=self.auth.seal(rs)
   self.review=(rs,g,text,raw,r,rt)
   return {"status":"awaiting_approval","token":rt,"source_sha":r["source_sha"],"receipt":ctl.copy(r),"steps":[r1,r2,r3],"saved":False,"executed":False}
  except (ValueError,TypeError,KeyError,RecursionError):self.cancel_pending();raise Hold("candidate held")
 def keep(self,token,source_sha,*,explicit_keep_event=False):
  self.require(explicit_keep_event)
  try:
   if not self.review:raise Hold("no review")
   scope,g,text,raw,r,exact=self.review
   self.current(scope,token,"review")
   if token!=exact or source_sha!=scope["source_sha"] or source_sha!=r["source_sha"] or c.digest(r)!=scope["receipt_sha"] or c.digest(g)!=scope["graph_sha"] or not f.verify(g,scope["graph_sha"],raw,r):raise Hold("source-proof")
   # Keep verified generated artifact in ordinary chat only, not project.
   # Auth is re-derived from current original turn and exact reviewed graph.
   a=self.host.authorize(self.chat,g,g,text);self.review=None
   mid=self.host.publish(self.chat,a,g)
   html,_,anchor=self.host.read(self.chat,mid,True)
   if html!=raw or anchor["source_sha"]!=source_sha:raise Hold("persisted proof")
   return {"status":"source_ready","id":mid,"source_sha":source_sha,"history":self.chat.history(),"project_written":False,"executed":False}
  except (ValueError,TypeError,KeyError,RecursionError):self.cancel_pending();raise Hold("keep held")
 def open_action(self,mid,action,*,explicit_event=False):
  self.require(explicit_event);return self.host.begin(self.chat,mid,action,explicit_ui=True)
 def consume_action(self,grant,action):
  if self.enabled is not True:self.host.cancel();raise Hold("feature disabled")
  return self.host.consume(self.chat,grant,action)
 def revoke(self,*,explicit_event=False):
  self.require(explicit_event);self.cancel_pending();self.host.rotate()
  return {"revoked":True,"history_preserved":True}
