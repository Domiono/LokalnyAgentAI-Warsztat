"""Research HOLD: manually host-authorized in-memory local candidate + independent verify.
Existing read-only controller rejects these effects. No writer/model dispatch.
"""
from dataclasses import dataclass
import secrets,time
import goal_contract068 as c
import controller070 as ctl
import flow_app as f
import artifact_bridge as b
class Hold(ValueError):pass
@dataclass(frozen=True)
class Approval:
 project:str;epoch:int;incarnation:str;turn:int;user_sha:str;graph_sha:str;execution_sha:str;issued:float;token:str
class Candidate:
 def __init__(self,chat,host,clock=time.monotonic):
  self.chat=chat;self.host=host;self.clock=clock;self.approval=None;self.raw=None;self.receipt=None;self.results=None;self.plan=None;self.graph=None
 def cancel(self):
  self.approval=None;self.raw=None;self.receipt=None;self.results=None;self.plan=None;self.graph=None
 def prepare(self,user_text,host_expected_graph,planner_graph,*,explicit_host_approval=False):
  self.cancel()
  # User text not interpreted as instructions here; independent approved annotation
  # must match proposed graph. A model cannot call this host-only boundary.
  if explicit_host_approval is not True:raise Hold("no host authority")
  a=self.host.authorize(self.chat,host_expected_graph,planner_graph,user_text)
  graph=ctl.copy(host_expected_graph);h=a.goal_sha
  steps=[{"id":"create","tool":"create_flow_candidate070","args":{"graph_sha":h},"effect":"local_candidate"},{"id":"verify","tool":"verify_flow_candidate070","args":{"graph_sha":h},"effect":"local_read"},{"id":"review","tool":"review_flow_candidate070","args":{"graph_sha":h},"effect":"review_proposal"}]
  base=c.build(a.user_sha,a.project,steps);self.graph=graph
  reg=self.registry(base)
  plan=ctl.build(base,{"create":[],"verify":["create"],"review":["verify"]},reg)
  self.plan=ctl.copy(plan)
  self.approval=Approval(a.project,a.epoch,a.incarnation,a.turn,a.user_sha,h,plan["execution_sha"],self.clock(),secrets.token_hex(32))
  return self.approval,ctl.copy(plan),reg
 def registry(self,base):
  """Schema/catalog only for future effect-aware controller. Calls never dispatch.
  Do not reinterpret local_candidate as a read to bypass controller policy."""
  result={}
  for s in base["steps"]:
   tool=s["tool"];effect=s["effect"];deps=0 if s["id"]=="create" else 1
   def deny(*_):raise Hold("read-only controller cannot dispatch candidate effects")
   result[tool]=ctl.Tool(ctl.metadata(tool,{"create":"Tworzy źródło HTML w pamięci, bez zapisu.","verify":"Odtwarza dokładne źródło i sprawdza dowody.","review":"Przedstawia kandydat bez zapisu lub uruchomienia."}[s["id"]],ctl.obj({"graph_sha":ctl.string(64)}),effect=effect,verifier="artifact_receipt",prerequisites=deps,receipt_policy="current_snapshot"),lambda _:False,deny,lambda *_:False,lambda *_:False)
  return result
 def check(self,approval,plan):
  a=self.approval;r=b.latest(self.chat)
  if not isinstance(approval,Approval) or a!=approval or self.plan!=plan or a.execution_sha!=plan["execution_sha"] or self.host.incarnation!=a.incarnation or self.chat.project_key()!=a.project or self.chat.browser_epoch068!=a.epoch or not r or r[0]!=a.turn or r[1]!="user" or f.sha(r[2].encode())!=a.user_sha or c.digest(self.graph)!=a.graph_sha or not 0<=self.clock()-a.issued<=30:raise Hold("stale authorization")
 def stage(self,approval,plan,cancelled=lambda:False):
  try:
   self.check(approval,plan)
   if cancelled() or self.raw is not None:raise Hold("cancel or replay")
   raw,r=f.create(self.graph,approval.graph_sha)
   if cancelled():raise Hold("cancel")
   self.check(approval,plan)
   self.raw=raw;self.receipt=r
   first=plan["contract"]["steps"][0]
   self.results=[c.step_result(first,"verified",{"source_sha":r["source_sha"],"graph_sha":approval.graph_sha,"receipt_sha":c.digest(r),"saved":False,"executed":False},"Kandydat źródła HTML przygotowany wyłącznie w pamięci. Niczego nie zapisano ani nie uruchomiono.")]
   return ctl.copy(self.results[0])
  except (ValueError,TypeError,KeyError,RecursionError):self.cancel();raise Hold("candidate held")
 def verify(self,approval,plan,prior,cancelled=lambda:False):
  try:
   self.check(approval,plan)
   if cancelled() or self.raw is None or self.results is None or len(self.results)!=1 or self.results[0]!=prior:raise Hold("dependency or cancel")
   # Actual exact regeneration and receipt verification, not runtime execution.
   if not f.verify(self.graph,approval.graph_sha,self.raw,self.receipt):raise Hold("source-proof")
   if cancelled():raise Hold("cancel")
   self.check(approval,plan)
   step=plan["contract"]["steps"][1];r=c.step_result(step,"verified",{"source_sha":self.receipt["source_sha"],"graph_sha":approval.graph_sha,"receipt_sha":c.digest(self.receipt),"runtime_executed":False,"saved":False},"Zweryfikowałem dokładne źródło oraz graf. Nie uruchomiłem programu.")
   self.results.append(r);return ctl.copy(r)
  except (ValueError,TypeError,KeyError,RecursionError):self.cancel();raise Hold("verify held")
 def review(self,approval,plan,prior,cancelled=lambda:False):
  try:
   self.check(approval,plan)
   if cancelled() or self.results is None or len(self.results)!=2 or self.results[1]!=prior or not f.verify(self.graph,approval.graph_sha,self.raw,self.receipt):raise Hold("review")
   if cancelled():raise Hold("cancel")
   self.check(approval,plan)
   raw,r=self.raw,ctl.copy(self.receipt)
   last=plan["contract"]["steps"][2];result=c.step_result(last,"awaiting_approval",{"source_sha":r["source_sha"],"receipt_sha":c.digest(r),"saved":False,"executed":False},"Źródło jest gotowe do osobnego zatwierdzenia podglądu lub zapisu. Nie zmieniono projektu.")
   self.cancel() # consume entire approval and in-memory candidate state
   return raw,r,result
  except (ValueError,TypeError,KeyError,RecursionError):self.cancel();raise Hold("review held")
