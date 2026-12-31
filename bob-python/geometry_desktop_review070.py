"""Optional host-only desktop geometry: ephemeral review, verified one-use export, no project write."""
import hashlib,hmac,secrets,time,subprocess,re
from pathlib import Path
import goal_contract068 as c
import geometry_chat_pilot as gp
from revision_pilot070 import nearest
from geometry_form070 import compile_form
class Hold(ValueError):pass
def need(b):
 if not b:raise Hold("Model niezatwierdzony lub nieaktualny. Niczego nie zapisano.")
def sha(b):return hashlib.sha256(b).hexdigest()
def file_sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
class LocalRuntime:
 def __init__(self,node,node_sha,script):
  self.node=Path(node);self.node_sha=node_sha;self.script=Path(script)
 def run(self,outcome,cancelled):
  need(not cancelled() and self.node.is_file() and not self.node.is_symlink() and file_sha(self.node)==self.node_sha)
  need(self.script.is_file() and not self.script.is_symlink() and sha(self.script.read_bytes())==gp.ENGINE_SHA)
  source=c.canonical(outcome["geometry"]).encode();need(len(source)<=16384)
  child=subprocess.Popen([str(self.node.resolve()),"--max-old-space-size=96",str(self.script.resolve())],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  end=time.monotonic()+12
  try:
   payload=source
   while True:
    need(not cancelled() and time.monotonic()<end)
    try:out,_=child.communicate(payload,timeout=.05);break
    except subprocess.TimeoutExpired:payload=None
   need(not cancelled() and child.returncode==0 and 100<=len(out)<=2*1024*1024);return out
  finally:
   if child.poll() is None:child.kill()
   child.communicate()
class Review:
 def __init__(self,runtime,*,enabled=False,clock=time.monotonic):
  self.runtime=runtime;self.enabled=enabled is True;self.clock=clock;self.key=secrets.token_bytes(32);self.epoch=0;self.cancel()
 def cancel(self):
  self.epoch+=1;self.scope=self.draft=self.selection=self.review=self.artifact=self.sha=self.ticket=None;self.until=0
 def seal(self,kind,value):
  return hmac.new(self.key,c.canonical([kind,self.epoch,self.scope,self.until,value]).encode(),hashlib.sha256).hexdigest()
 def current(self,scope):return self.enabled and gp.num(self.clock(),0,1e15) and self.clock()<=self.until and scope==self.scope and isinstance(scope,str) and re.fullmatch(r"[a-f0-9]{64}",scope) is not None
 def owned(self,epoch):
  return self.epoch==epoch
 def cancel_owned(self,epoch):
  if self.owned(epoch):self.cancel()
 def deadline(self,epoch,seconds):
  result=self.clock()+seconds;need(self.owned(epoch));return result
 @staticmethod
 def same(a,b):
  return type(a) is str and type(b) is str and re.fullmatch(r"[a-f0-9]{64}",a) is not None and re.fullmatch(r"[a-f0-9]{64}",b) is not None and hmac.compare_digest(a,b)
 def offer(self,form,scope,explicit=False):
  # Invalid input must not revoke a previously valid review.
  need(self.enabled and explicit is True and isinstance(scope,str) and re.fullmatch(r"[a-f0-9]{64}",scope) is not None)
  outcome,checks,summary=compile_form(form);gp.valid(outcome)
  until=self.deadline(self.epoch,30);self.cancel();self.scope=scope;self.until=until
  self.selection=(outcome,checks,summary);self.draft=self.seal("draft",c.digest([outcome,checks,summary]))
  return self.draft,summary
 def select(self,token,scope,*,explicit=False,confirmed_idle=lambda:False,cancelled=lambda:False):
  # Foreign/stale token is never allowed to mutate the current slot.
  need(self.same(token,self.draft) and self.selection is not None)
  epoch=self.epoch;outcome,checks,_=self.selection
  try:
   need(self.current(scope) and explicit is True and not cancelled() and self.owned(epoch) and self.same(token,self.draft))
   until=self.deadline(epoch,20);self.draft=None;self.until=until
   need(confirmed_idle() is True and self.current(scope) and self.owned(epoch) and not cancelled() and self.owned(epoch))
   receipt=self.runtime.run(outcome,cancelled);need(self.current(scope) and self.owned(epoch) and not cancelled() and self.owned(epoch))
   raw,preview,proof=gp.verify(outcome,receipt)
   v,f,_=gp.verify_mesh(c.canonical(outcome["geometry"]).encode(),receipt)
   for check in checks:
    actual=nearest(v,f,check);expected=check["distance"]
    need(actual is None if expected is None else actual is not None and abs(actual-expected)<=.001)
   need(self.current(scope) and self.owned(epoch) and not cancelled() and self.owned(epoch))
   until=self.deadline(epoch,60);self.artifact=bytes(raw);self.sha=sha(raw);self.selection=None;self.until=until;self.review=self.seal("review",self.sha)
   return self.review,self.sha,bytes(preview),proof
  except Exception:self.cancel_owned(epoch);raise Hold("Nie potwierdziłem modelu. Niczego nie zapisano.")
 def begin_export(self,token,expected,scope,explicit=False):
  need(self.same(token,self.review))
  epoch=self.epoch
  try:
   need(self.current(scope) and self.owned(epoch) and explicit is True and self.artifact is not None and expected==self.sha==sha(self.artifact) and self.ticket is None)
   until=self.deadline(epoch,120);self.review=None;self.until=until;self.ticket=self.seal("one-export",self.sha);return self.ticket
  except Exception:self.cancel_owned(epoch);raise
 def consume_export(self,ticket,scope,explicit=False):
  need(self.same(ticket,self.ticket))
  epoch=self.epoch
  try:
   need(self.current(scope) and self.owned(epoch) and explicit is True and self.artifact is not None and sha(self.artifact)==self.sha)
   return bytes(self.artifact)
  finally:self.cancel_owned(epoch)
 def discard(self,token,scope,explicit=False):
  need(any(self.same(token,t) for t in (self.draft,self.review,self.ticket)))
  epoch=self.epoch
  try:need(self.current(scope) and self.owned(epoch) and explicit is True)
  finally:self.cancel_owned(epoch)
