"""Feature-OFF host-only CSG review candidate. No production router or model authority."""
from dataclasses import dataclass
import hashlib,io,json,math,secrets,subprocess,time,zipfile
from pathlib import Path
import goal_contract068 as c
import controller070 as ctl
from auth070 import Auth
from geometry.verify import verify as verify_mesh,glb
from scene_render066 import scene
from glb_preview060 import raster
from personal_memory import sensitive
from project_read import scrub
KIND="local_csg_candidate070_HOLD"
FILES=("model.glb","preview.png","plan.json","receipt.json","report.json")
CAP=4*1024*1024
ENGINE_SHA="f525bd0c345aa9346268e32586afb85cea4b283594e64883bf4ed634ee21f80a"
class Hold(ValueError):pass
def require(x,m="held"):
 if not x:raise Hold(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def latest(chat):return chat.db.execute("SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
def copy(x):return ctl.copy(x)
def unique(pairs):
 d={}
 for k,v in pairs:
  require(k not in d,"duplicate key");d[k]=v
 return d
def json_exact(raw):return json.loads(raw,object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(Hold("nonfinite JSON")))
def num(x,a,b):return type(x) in (float,int) and math.isfinite(x) and a<=x<=b
def vec(x,a,b):return isinstance(x,list) and len(x)==3 and all(num(v,a,b) for v in x)
def fields(x,keys):return isinstance(x,dict) and set(x)==set(keys.split())
def valid(approved):
 require(fields(approved,"geometry proof"),"outcome")
 g=approved["geometry"];p=approved["proof"]
 require(fields(g,"schema units shape material") and g["schema"]=="bob.csg.1" and g["units"]=="m","geometry")
 m=g["material"];require(fields(m,"baseColor metallic roughness") and vec(m["baseColor"],0,1) and num(m["metallic"],0,1) and num(m["roughness"],0,1),"material")
 require(c.bounded_json(g,16384),"input size")
 count=est=0
 def shape(s,depth):
  nonlocal count,est
  count+=1;require(depth<=7 and count<=40 and isinstance(s,dict),"tree")
  op=s.get("op")
  if op=="box":require(fields(s,"op size") and vec(s["size"],.005,5),"box");est+=12
  elif op in ("sphere","cylinder"):
   require(fields(s,"op radius segments" if op=="sphere" else "op height radiusLow radiusHigh segments"),"shape")
   n=s["segments"];require(type(n)==int and n%4==0 and 12<=n<=(48 if op=="sphere" else 64),"segments")
   if op=="sphere":require(num(s["radius"],.005,2.5),"radius");est+=2*n*n
   else:require(num(s["height"],.005,5) and num(s["radiusLow"],.005,2.5) and num(s["radiusHigh"],0,2.5),"cylinder");est+=4*n
  elif op in ("translate","rotate","scale"):
   require(fields(s,"op value shape"),"transform")
   lo,hi={"translate":(-5,5),"rotate":(-360,360),"scale":(.1,5)}[op];require(vec(s["value"],lo,hi),"vector");shape(s["shape"],depth+1)
  elif op in ("union","difference","intersection"):
   require(fields(s,"op shapes") and isinstance(s["shapes"],list) and 2<=len(s["shapes"])<=8,"boolean")
   for k in s["shapes"]:shape(k,depth+1)
  else:raise Hold("unknown operation")
  require(est<=16000,"estimated mesh budget")
 shape(g["shape"],0)
 require(fields(p,"bounds genus volume_range rays") and isinstance(p["bounds"],list) and len(p["bounds"])==2 and all(vec(v,-15,15) for v in p["bounds"]) and all(a<b for a,b in zip(*p["bounds"])),"bounds")
 require(type(p["genus"])==int and 0<=p["genus"]<=20 and isinstance(p["volume_range"],list) and len(p["volume_range"])==2 and all(num(x,1e-10,1000) for x in p["volume_range"]) and p["volume_range"][0]<p["volume_range"][1],"volume")
 require(isinstance(p["rays"],list) and 1<=len(p["rays"])<=8,"rays")
 for ray in p["rays"]:
  require(fields(ray,"origin axis direction hit") and vec(ray["origin"],-15,15) and type(ray["axis"])==int and 0<=ray["axis"]<=2 and type(ray["direction"])==int and ray["direction"] in (-1,1) and type(ray["hit"])==bool,"ray")
 require(c.bounded_json(p,4096),"proof")
 return copy(approved)
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def ray_hit(v,faces,r):
 direction=[0,0,0];direction[r["axis"]]=r["direction"];origin=r["origin"]
 for ai,bi,ci in faces:
  a,b,d=v[ai],v[bi],v[ci];e1,e2=sub(b,a),sub(d,a);q=cross(direction,e2);det=dot(e1,q)
  if abs(det)<1e-12:continue
  t=sub(origin,a);u=dot(t,q)/det
  if not -1e-8<=u<=1+1e-8:continue
  s=cross(t,e1);w=dot(direction,s)/det
  if w>=-1e-8 and u+w<=1+1e-8 and dot(e2,s)/det>1e-8:return True
 return False
def verify(approved,receipt):
 a=valid(approved);source=c.canonical(a["geometry"]).encode()
 require(isinstance(receipt,bytes) and 100<=len(receipt)<=2*1024*1024,"receipt size")
 r=json_exact(receipt);require(fields(r,"schema source_sha256 wasm_sha256 material vertices triangles reported_volume") and r["schema"]=="bob.csg.receipt.1","receipt schema")
 v,f,m=verify_mesh(source,receipt);p=a["proof"]
 require(all(abs(x-y)<=1e-5 for x,y in zip(m["bounds"][0]+m["bounds"][1],p["bounds"][0]+p["bounds"][1])) and m["genus"]==p["genus"] and p["volume_range"][0]<=m["volume"]<=p["volume_range"][1],"semantic goal bounds/topology")
 require(all(ray_hit(v,f,r)==r["hit"] for r in p["rays"]),"semantic ray mismatch")
 raw=glb(v,f,a["geometry"])
 triangles,metrics,_=scene(raw)
 require(len(triangles)==m["triangles"],"GLB independent parser count")
 # Source Z-up -> glTF Y-up, same geometry.
 bounds=[m["bounds"][0][0],m["bounds"][0][2],-m["bounds"][1][1]]+[m["bounds"][1][0],m["bounds"][1][2],-m["bounds"][0][1]]
 require(all(abs(x-y)<1e-5 for x,y in zip(metrics["lo"]+metrics["hi"],bounds)),"GLB bounds")
 png=raster(triangles,"iso")
 return raw,png,{**m,"geometry_sha":sha(source),"proof_sha":c.digest(p),"glb_sha":sha(raw),"preview_sha":sha(png),"preview":"geometry_only","model_invoked":False,"network":"none","source_written":False}
def package(approved,receipt):
 raw,png,proof=verify(approved,receipt)
 entries={"model.glb":raw,"preview.png":png,"plan.json":c.canonical(approved).encode(),"receipt.json":receipt,"report.json":c.canonical(proof).encode()}
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
  for n in FILES:
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_STORED;z.writestr(i,entries[n])
 archive=out.getvalue();require(len(archive)<=CAP,"archive cap")
 return archive,proof
def unpack(archive):
 require(type(archive)==bytes and 22<=len(archive)<=CAP,"archive size")
 with zipfile.ZipFile(io.BytesIO(archive)) as z:
  require(z.namelist()==list(FILES) and not z.comment and all(0<i.file_size<=2*1024*1024 and i.compress_type==zipfile.ZIP_STORED and not i.flag_bits&1 for i in z.infolist()),"archive members")
  plan=json_exact(z.read("plan.json"));receipt=z.read("receipt.json")
  rebuilt,p=package(plan,receipt)
  require(archive==rebuilt,"archive hash proof")
  return z.read("preview.png"),z.read("model.glb"),p,plan
def engine(script,approved,cancelled,seconds=12):
 require(0<seconds<=12 and not cancelled(),"cancel")
 script=Path(script);require(not script.is_symlink() and script.is_file() and script.stat().st_size<=32768 and sha(script.read_bytes())==ENGINE_SHA,"trusted local engine")
 source=c.canonical(approved["geometry"]).encode();require(len(source)<=16384,"input")
 child=subprocess.Popen(["node","--max-old-space-size=96",str(script.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 deadline=time.monotonic()+seconds
 try:
  payload=source
  while True:
   require(not cancelled() and time.monotonic()<deadline,"cancel/deadline")
   try:
    data,err=child.communicate(payload,timeout=.05);break
   except subprocess.TimeoutExpired:payload=None
  require(not cancelled() and child.returncode==0 and 100<=len(data)<=2*1024*1024,"worker held")
  return data
 finally:
  if child.poll() is None:child.kill()
  child.communicate()
@dataclass(frozen=True)
class Grant:
 action:str;mid:int;project:str;epoch:int;incarnation:str;archive_sha:str;issued:float;token:str
class Pilot:
 def __init__(self,state,key,script,*,enabled=False,clock=time.monotonic):
  require(type(enabled)==bool,"flag")
  self.state=state;self.chat=state.chat;self.clock=clock;self.enabled=enabled;self.script=script
  self.auth=Auth(key,b"BobAI/csg-candidate070/1\0");self.incarnation=secrets.token_hex(32);self.cancel()
 def guard(self,event):require(self.enabled is True and event is True,"feature disabled/no host event")
 def cancel(self):self.pending=self.review=self.grant=None
 def rotate(self):self.cancel();self.incarnation=secrets.token_hex(32)
 def legacy(self,name,data):
  if self.enabled and name in ("chat_send","chat_clear"):self.cancel()
  if self.enabled and name=="chat_clear":self.rotate()
  return self.state.action(name,data)
 def scope(self,text,approved):
  row=latest(self.chat);return {"project":self.chat.project_key(),"epoch":self.chat.browser_epoch068,"incarnation":self.incarnation,"turn":row[0],"request_sha":sha(text.encode()),"outcome_sha":c.digest(approved),"issued_ms":int(self.clock()*1000),"nonce":secrets.token_hex(16)}
 def current(self,scope,token):
  row=latest(self.chat)
  require(self.auth.open(token)==scope and scope["project"]==self.chat.project_key() and scope["epoch"]==self.chat.browser_epoch068 and scope["incarnation"]==self.incarnation and row and row[0]==scope["turn"] and row[1]=="user" and sha(row[2].encode())==scope["request_sha"] and 0<=int(self.clock()*1000)-scope["issued_ms"]<=30000,"stale authority")
 def advisory(self,text,proposed,*,explicit_event=False):
  self.guard(explicit_event);self.cancel()
  require(isinstance(text,str) and 1<=len(text)<=1000 and not sensitive(text) and scrub(text)==text,"private or invalid")
  a=valid(proposed);self.chat.add("user",text);scope=self.scope(text,a);token=self.auth.seal(scope)
  self.pending=(scope,token,a)
  return {"status":"advisory_only","token":token,"outcome":copy(a),"outcome_sha":scope["outcome_sha"],"saved":False}
 def contract(self,scope):
  args={"outcome_sha":scope["outcome_sha"]};steps=[{"id":i,"tool":t,"effect":e,"args":args.copy()} for i,t,e in (("create","create_csg_candidate070","local_candidate"),("verify","verify_csg_candidate070","local_read"),("review","review_csg_candidate070","review_proposal"))]
  base=c.build(scope["request_sha"],scope["project"],steps,network="none",max_steps=3)
  registry={}
  for s in steps:
   def deny(*_):raise Hold("read-only controller")
   t=s["tool"];registry[t]=ctl.Tool(ctl.metadata(t,"Host-only geometry candidate review",ctl.obj({"outcome_sha":ctl.string(64)}),effect=s["effect"],verifier="artifact_receipt",prerequisites=0 if s["id"]=="create" else 1,receipt_policy="current_snapshot"),lambda _:False,deny,lambda *_:False,lambda *_:False)
  plan=ctl.build(base,{"create":[],"verify":["create"],"review":["verify"]},registry)
  require(not ctl.valid_plan(plan,registry,plan),"read-only controller unexpectedly allows effects")
  return plan
 def select(self,token,independent_approved,*,explicit_event=False,cancelled=lambda:False):
  self.guard(explicit_event)
  try:
   require(self.pending is not None,"no advisory");scope,exact,a=self.pending
   self.current(scope,token);require(token==exact and a==valid(independent_approved) and c.digest(a)==scope["outcome_sha"],"independent approval")
   self.pending=None;plan=self.contract(scope);steps=plan["contract"]["steps"];require(not cancelled(),"cancel")
   receipt=engine(self.script,a,cancelled);self.current(scope,token);require(not cancelled(),"cancel")
   r1=c.step_result(steps[0],"verified",{"receipt_sha":sha(receipt),"source_written":False},"Kandydat geometrii utworzony wyłącznie w pamięci, bez zapisu.")
   archive,proof=package(a,receipt);preview,raw,check,approved=unpack(archive);require(check==proof and approved==a,"verify")
   self.current(scope,token);require(not cancelled(),"cancel")
   r2=c.step_result(steps[1],"verified",proof,"Sprawdziłem rzeczywistą geometrię, wymiary, topologię i materiał.")
   rr={**scope,"stage":"review","archive_sha":sha(archive),"plan_sha":plan["execution_sha"],"issued_ms":int(self.clock()*1000),"nonce":secrets.token_hex(16)}
   rt=self.auth.seal(rr);self.review=(rr,rt,archive,proof)
   r3=c.step_result(steps[2],"awaiting_approval",{"archive_sha":rr["archive_sha"],"saved":False},"Podgląd geometrii; zachowanie w rozmowie wymaga oddzielnej zgody. Nie zapisałem projektu.")
   return {"status":"awaiting_approval","token":rt,"archive_sha":rr["archive_sha"],"preview":preview,"proof":copy(proof),"steps":[r1,r2,r3],"saved":False}
  except Exception:self.cancel();raise Hold("candidate held")
 def keep(self,token,archive_sha,*,explicit_event=False):
  self.guard(explicit_event)
  try:
   require(self.review is not None,"no review");scope,exact,archive,proof=self.review
   self.current(scope,token);require(token==exact and archive_sha==scope["archive_sha"]==sha(archive),"review proof")
   _,_,checked,a=unpack(archive);require(checked==proof and c.digest(a)==scope["outcome_sha"],"archive changed")
   self.current(scope,token);self.review=None
   # Archive-only normal chat storage; generic media/download routes refuse this
   # unrecognized special kind, and our explicit one-use retrieval verifies it.
   with self.chat.db:
    mid=self.chat.add("assistant","Zweryfikowany kandydat modelu 3D. Podgląd geometrii, nie render fotograficzny. Projekt bez zmian.",archive=archive,archive_only=True,commit=False)
    anchor={"kind":KIND,"project":scope["project"],"incarnation":self.incarnation,"mid":mid,"archive_sha":archive_sha,"outcome_sha":scope["outcome_sha"]}
    token=self.auth.seal(anchor);self.chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(mid,c.canonical({**anchor,"auth":token})))
   return {"status":"candidate_ready","id":mid,"saved_chat":True,"project_written":False}
  except Exception:self.cancel();raise Hold("keep held")
 def read(self,mid):
  require(type(mid)==int and mid>0,"row")
  row=self.chat.db.execute("""SELECT a.detail,p.archive,p.png,p.url FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id JOIN chat_media p ON p.message_id=m.id
   WHERE m.id=? AND m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
   AND m.id IN (SELECT id FROM chat_messages ORDER BY id DESC LIMIT 40) AND length(a.detail)<=16384 AND typeof(p.archive)='blob' AND length(p.archive) BETWEEN 1 AND ?""",(mid,CAP)).fetchone()
  require(row and row[2] is None and row[3] is None,"visibility")
  a=json_exact(row[0]);unsigned={k:v for k,v in a.items() if k!="auth"}
  require(fields(a,"kind project incarnation mid archive_sha outcome_sha auth") and a["kind"]==KIND and a["mid"]==mid and a["project"]==self.chat.project_key() and a["incarnation"]==self.incarnation and self.auth.open(a["auth"])==unsigned and a["archive_sha"]==sha(row[1]),"anchor")
  png,raw,p,approved=unpack(row[1]);require(a["outcome_sha"]==c.digest(approved),"outcome")
  return png,raw,row[1],a
 def begin(self,mid,action,*,explicit_event=False):
  self.guard(explicit_event);self.grant=None;require(action in ("preview","export_glb","export_zip"),"action")
  _,_,_,a=self.read(mid);g=Grant(action,mid,a["project"],self.chat.browser_epoch068,self.incarnation,a["archive_sha"],self.clock(),secrets.token_hex(32));self.grant=g;return g
 def consume(self,g,action):
  old=self.grant;self.grant=None
  require(self.enabled is True and isinstance(g,Grant) and old==g and g.action==action and g.project==self.chat.project_key() and g.epoch==self.chat.browser_epoch068 and g.incarnation==self.incarnation and 0<=self.clock()-g.issued<=30,"grant")
  png,raw,archive,a=self.read(g.mid);require(g.archive_sha==a["archive_sha"],"changed")
  return (png,"image/png") if action=="preview" else (raw,"model/gltf-binary") if action=="export_glb" else (archive,"application/zip")
