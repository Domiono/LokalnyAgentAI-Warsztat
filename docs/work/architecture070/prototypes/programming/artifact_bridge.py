"""Rebuilt HOLD bridge using real ChatAgent storage. Host-only ephemeral incarnation/key.
No production router, durable protected key, native SAF or browser wiring.
"""
import base64,hashlib,hmac,io,json,re,secrets,time,zipfile
from dataclasses import dataclass
import goal_contract068 as c
import flow_app as f
KIND="offline_flow_app070"
FILES=["app.html","goal.json","receipt.json"];CAP=30000
class Hold(ValueError):pass
@dataclass(frozen=True)
class Auth:
 project:str; turn:int; epoch:int; user_sha:str; goal_sha:str; incarnation:str
@dataclass(frozen=True)
class Grant:
 action:str;project:str;mid:int;epoch:int;source:str;archive:str;incarnation:str;time:float;token:str
def latest(chat):return chat.db.execute("SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
def package(goal):
 html,r=f.create(goal,c.digest(goal));data={"app.html":html,"goal.json":c.canonical(goal).encode(),"receipt.json":c.canonical(r).encode()}
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
  for n in FILES:
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_STORED;z.writestr(i,data[n])
 raw=out.getvalue()
 if len(raw)>CAP:raise Hold("size")
 return raw,r
def verify_archive(raw):
 if not isinstance(raw,bytes) or not 22<=len(raw)<=CAP:raise Hold("size")
 try:
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if z.comment or z.namelist()!=FILES or any(i.file_size>20000 or i.compress_type!=zipfile.ZIP_STORED or i.flag_bits&1 for i in z.infolist()):raise Hold("members")
   g=json.loads(z.read("goal.json"));r=json.loads(z.read("receipt.json"));html=z.read("app.html")
  expected,er=package(g)
  if raw!=expected or r!=er or not f.verify(g,c.digest(g),html,r):raise Hold("proof")
  return html,r
 except (ValueError,TypeError,KeyError,zipfile.BadZipFile,RecursionError) as e:raise Hold("proof") from e
class Host:
 def __init__(self,key,clock=time.monotonic):
  if type(key) is not bytes or len(key)!=32:raise Hold("key")
  self.key=key;self.clock=clock;self.rotate()
 def rotate(self):
  # Must be called by actual host clear/reset boundary, never model or DB.
  self.incarnation=secrets.token_hex(32);self.active=None
 def sign(self,a):return hmac.new(self.key,c.canonical(a).encode(),hashlib.sha256).hexdigest()
 def authorize(self,chat,expected,actual,user_text):
  if expected!=actual:raise Hold("authority")
  f.compile_goal(expected);r=latest(chat)
  if not r or r[1]!="user" or r[2]!=user_text:raise Hold("turn")
  return Auth(chat.project_key(),r[0],chat.browser_epoch068,f.sha(user_text.encode()),c.digest(expected),self.incarnation)
 def check(self,chat,a,g):
  r=latest(chat)
  if not isinstance(a,Auth) or a.incarnation!=self.incarnation or a.project!=chat.project_key() or a.epoch!=chat.browser_epoch068 or not r or r[0]!=a.turn or r[1]!="user" or f.sha(r[2].encode())!=a.user_sha or c.digest(g)!=a.goal_sha:raise Hold("stale")
 def publish(self,chat,a,g):
  self.check(chat,a,g);raw,r=package(g);verify_archive(raw);self.check(chat,a,g)
  with chat.db:
   mid=chat.add("assistant","Przygotowałem lokalny program HTML. Podgląd lub zapis źródła są osobnymi działaniami. To nie APK.",archive=raw,commit=False,archive_only=True)
   anchor={"kind":KIND,"project":a.project,"mid":mid,"incarnation":self.incarnation,"row":secrets.token_hex(32),"user_sha":a.user_sha,"goal_sha":a.goal_sha,"source_sha":r["source_sha"],"archive_sha":f.sha(raw),"receipt_sha":c.digest(r)}
   anchor["auth"]=self.sign(anchor)
   chat.db.execute("INSERT INTO chat_anchors VALUES(?,?)",(mid,c.canonical(anchor)))
  return mid
 def read(self,chat,mid,only_latest=False):
  if type(mid) is not int or mid<1 or (only_latest and (not latest(chat) or latest(chat)[0]!=mid)):raise Hold("row")
  row=chat.db.execute("""SELECT a.detail,p.archive,p.png,p.url FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id JOIN chat_media p ON p.message_id=m.id
   WHERE m.id=? AND m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
   AND m.id IN (SELECT id FROM chat_messages ORDER BY id DESC LIMIT 40) AND typeof(p.archive)='blob' AND length(p.archive) BETWEEN 1 AND ?""",(mid,CAP)).fetchone()
  if not row or row[2] is not None or row[3] is not None:raise Hold("visibility")
  try:a=json.loads(row[0])
  except (ValueError,TypeError):raise Hold("anchor")
  keys={"kind","project","mid","incarnation","row","user_sha","goal_sha","source_sha","archive_sha","receipt_sha","auth"}
  if not isinstance(a,dict) or set(a)!=keys or a["kind"]!=KIND or a["mid"]!=mid or a["project"]!=chat.project_key() or a["incarnation"]!=self.incarnation or not all(isinstance(a[k],str) and re.fullmatch(r"[a-f0-9]{64}",a[k]) for k in keys-{"kind","mid"}):raise Hold("anchor-scope")
  if not hmac.compare_digest(a["auth"],self.sign({k:v for k,v in a.items() if k!="auth"})):raise Hold("anchor-auth")
  html,r=verify_archive(row[1])
  if a["source_sha"]!=r["source_sha"] or a["archive_sha"]!=f.sha(row[1]) or a["receipt_sha"]!=c.digest(r) or a["goal_sha"]!=r["goal_sha"]:raise Hold("anchor-proof")
  return html,row[1],a
 def begin(self,chat,mid,action,explicit_ui=False):
  self.active=None
  if explicit_ui is not True or action not in ("preview","export_html","export_zip"):raise Hold("authority")
  _,_,a=self.read(chat,mid,only_latest=action=="preview")
  g=Grant(action,a["project"],mid,chat.browser_epoch068,a["source_sha"],a["archive_sha"],self.incarnation,self.clock(),secrets.token_hex(32));self.active=g;return g
 def cancel(self):self.active=None
 def consume(self,chat,g,action):
  old=self.active;self.active=None
  if not isinstance(g,Grant) or old!=g or g.action!=action or g.incarnation!=self.incarnation or g.project!=chat.project_key() or g.epoch!=chat.browser_epoch068 or not 0<=self.clock()-g.time<=30:raise Hold("grant")
  html,archive,a=self.read(chat,g.mid,only_latest=action=="preview")
  if g.source!=a["source_sha"] or g.archive!=a["archive_sha"]:raise Hold("changed")
  if action=="preview":
   b64=base64.b64encode(bytes.fromhex(f.RUNTIME_SHA)).decode()
   return html,{"Content-Type":"text/html; charset=utf-8","Cache-Control":"no-store","X-Content-Type-Options":"nosniff","Referrer-Policy":"no-referrer","Content-Security-Policy":f"default-src 'none'; script-src 'sha256-{b64}'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'; sandbox allow-scripts; frame-ancestors 'self'"}
  return (html,"Bob-program.html","text/html") if action=="export_html" else (archive,"Bob-program-source.zip","application/zip")
