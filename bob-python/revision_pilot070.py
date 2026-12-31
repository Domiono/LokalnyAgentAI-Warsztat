"""Feature-OFF exact typed revision of a kept CSG artifact. Host-only; no generic model authority."""
import io,json,math,secrets,zipfile
import goal_contract068 as c
import geometry_chat_pilot as gp
from geometry.verify import verify as verified_mesh
def get(node,path):
 for k in path:
  if isinstance(node,dict):
   gp.require(isinstance(k,str) and k in node,"path");node=node[k]
  elif isinstance(node,list):
   gp.require(type(k)==int and 0<=k<len(node),"index");node=node[k]
  else:raise gp.Hold("leaf path")
 return node
def revise(old,changes,proof):
 gp.require(isinstance(changes,list) and 1<=len(changes)<=8 and c.bounded_json(changes,8192),"revision size")
 prior=gp.valid(old);geometry=gp.copy(prior["geometry"]);paths=[]
 for ch in changes:
  gp.require(gp.fields(ch,"path before_sha value") and isinstance(ch["path"],list) and 1<=len(ch["path"])<=12 and ch["path"][0] in ("shape","material"),"revision schema")
  path=ch["path"];gp.require(all(type(k) in (str,int) for k in path),"path type")
  gp.require(not any(path[:len(x)]==x or x[:len(path)]==path for x in paths),"overlapping changes");paths.append(path)
  original=get(prior["geometry"],path);gp.require(ch["before_sha"]==c.digest(original) and ch["value"]!=original,"stale/no-op")
  node=get(geometry,path[:-1]);node[path[-1]]=gp.copy(ch["value"])
 return gp.valid({"geometry":geometry,"proof":proof})
def nearest(v,f,r):
 direction=[0,0,0];direction[r["axis"]]=r["direction"];origin=r["origin"];best=None
 for ai,bi,ci in f:
  a,b,d=v[ai],v[bi],v[ci];e1,e2=gp.sub(b,a),gp.sub(d,a);q=gp.cross(direction,e2);det=gp.dot(e1,q)
  if abs(det)<1e-12:continue
  t=gp.sub(origin,a);u=gp.dot(t,q)/det
  if not -1e-8<=u<=1+1e-8:continue
  s=gp.cross(t,e1);w=gp.dot(direction,s)/det
  if w<-1e-8 or u+w>1+1e-8:continue
  dist=gp.dot(e2,s)/det
  if dist>1e-8 and (best is None or dist<best):best=dist
 return best
def verified_plan(archive):
 # Called only immediately after Pilot.read has regenerated & authenticated the
 # exact archive; do not reraster the same bytes merely to read its typed plan.
 with zipfile.ZipFile(io.BytesIO(archive)) as z:return gp.valid(gp.json_exact(z.read("plan.json")))
def measurements(archive,a,checks):
 gp.require(isinstance(checks,list) and 1<=len(checks)<=8 and c.bounded_json(checks,2048),"measurement bounds")
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  receipt=z.read("receipt.json")
 v,f,_=verified_mesh(c.canonical(a["geometry"]).encode(),receipt);results=[]
 for r in checks:
  gp.require(gp.fields(r,"origin axis direction distance") and gp.vec(r["origin"],-15,15) and type(r["axis"])==int and 0<=r["axis"]<=2 and type(r["direction"])==int and r["direction"] in (-1,1) and (r["distance"] is None or gp.num(r["distance"],1e-7,30)),"measurement")
  d=nearest(v,f,r);expected=r["distance"]
  gp.require(d is None if expected is None else d is not None and abs(d-expected)<=1e-4,"ray distance semantic mismatch")
  results.append({"axis":r["axis"],"direction":r["direction"],"origin":r["origin"],"actual_distance":d})
 return results
class RevisionPilot(gp.Pilot):
 def cancel(self):
  super().cancel();self.rev=None
 def advisory_revision(self,text,mid,source_sha,changes,proof,checks,*,explicit_event=False):
  self.guard(explicit_event);self.cancel()
  try:
   row=gp.latest(self.chat);gp.require(row and row[0]==mid and row[1]=="assistant","explicit immediate prior kept model")
   _,_,archive,anchor=self.read(mid);gp.require(anchor["archive_sha"]==source_sha==gp.sha(archive),"source SHA")
   old=verified_plan(archive);outcome=revise(old,changes,proof)
   gp.require(isinstance(checks,list) and 1<=len(checks)<=8 and c.bounded_json(checks,2048),"measurement scope")
   base=super().advisory(text,outcome,explicit_event=True)
   scope={"stage":"revision_advisory","source_mid":mid,"source_sha":source_sha,"source_outcome_sha":c.digest(old),"changes_sha":c.digest(changes),"checks_sha":c.digest(checks),"outcome_sha":c.digest(outcome),"base_token_sha":gp.sha(base["token"].encode()),"nonce":secrets.token_hex(16)}
   token=self.auth.seal(scope)
   self.rev=(scope,token,base["token"],gp.copy(changes),gp.copy(proof),gp.copy(checks),outcome)
   return {"status":"revision_advisory_only","token":token,"source_sha":source_sha,"outcome":gp.copy(outcome),"changes":gp.copy(changes),"checks":gp.copy(checks),"saved":False}
  except Exception:self.cancel();raise gp.Hold("revision held")
 def source_current(self,scope):
  _,_,archive,a=self.read(scope["source_mid"])
  gp.require(gp.sha(archive)==scope["source_sha"]==a["archive_sha"],"source changed")
  old=verified_plan(archive);gp.require(c.digest(old)==scope["source_outcome_sha"],"source outcome changed")
  return old
 def select(self,*args,**kwargs):
  gp.require(self.rev is None,"use revision selection");return super().select(*args,**kwargs)
 def keep(self,*args,**kwargs):
  gp.require(self.rev is None,"use revision keep");return super().keep(*args,**kwargs)
 def select_revision(self,token,approved_changes,approved_proof,approved_checks,*,explicit_event=False,cancelled=lambda:False):
  self.guard(explicit_event)
  try:
   gp.require(self.rev is not None,"no revision");scope,exact,base_token,changes,proof,checks,outcome=self.rev
   gp.require(scope["stage"]=="revision_advisory" and token==exact and self.auth.open(token)==scope and gp.sha(base_token.encode())==scope["base_token_sha"],"revision token")
   gp.require(changes==approved_changes and proof==approved_proof and checks==approved_checks and c.digest(changes)==scope["changes_sha"] and c.digest(checks)==scope["checks_sha"],"independent exact change approval")
   old=self.source_current(scope);gp.require(revise(old,changes,proof)==outcome and c.digest(outcome)==scope["outcome_sha"],"revision scope")
   result=super().select(base_token,outcome,explicit_event=True,cancelled=cancelled)
   self.source_current(scope);gp.require(not cancelled(),"cancel")
   rscope,rt,archive,rproof=self.review
   observed=measurements(archive,outcome,checks);gp.require(not cancelled(),"cancel")
   newscope={**scope,"stage":"revision_review","archive_sha":gp.sha(archive),"review_token_sha":gp.sha(rt.encode()),"measurement_sha":c.digest(observed)}
   newtoken=self.auth.seal(newscope);self.rev=(newscope,newtoken,rt,changes,proof,checks,outcome)
   result.update(status="revision_awaiting_approval",token=newtoken,previous_archive_sha=scope["source_sha"],measurements=observed)
   return result
  except Exception:self.cancel();raise gp.Hold("revision held")
 def keep_revision(self,token,archive_sha,*,explicit_event=False):
  self.guard(explicit_event)
  started=False
  try:
   gp.require(self.rev is not None and self.review is not None,"no revision review")
   scope,exact,base_token,changes,proof,checks,outcome=self.rev
   gp.require(scope["stage"]=="revision_review" and token==exact and self.auth.open(token)==scope and gp.sha(base_token.encode())==scope["review_token_sha"] and archive_sha==scope["archive_sha"],"revision review")
   gp.require(not self.chat.db.in_transaction,"unrelated transaction")
   self.chat.db.execute("BEGIN IMMEDIATE");started=True
   old=self.source_current(scope);gp.require(revise(old,changes,proof)==outcome,"source changed")
   archive=self.review[2];gp.require(gp.sha(archive)==archive_sha and c.digest(measurements(archive,outcome,checks))==scope["measurement_sha"],"candidate proof")
   # Keep validates signed current turn and exact artifact in same transaction.
   # The base method commits through its own Db context; older kept row is not edited.
   result=super().keep(base_token,archive_sha,explicit_event=True)
   self.rev=None;started=False
   receipt={"kind":"revision_receipt070_ephemeral","source_mid":scope["source_mid"],"source_sha":scope["source_sha"],"new_mid":result["id"],"new_sha":archive_sha,"changes_sha":scope["changes_sha"],"measurement_sha":scope["measurement_sha"],"project_written":False}
   return {**result,"status":"revision_ready","receipt":receipt,"receipt_auth":self.auth.seal(receipt)}
  except Exception:
   if started and self.chat.db.in_transaction:self.chat.db.rollback()
   self.cancel();raise gp.Hold("revision held")
