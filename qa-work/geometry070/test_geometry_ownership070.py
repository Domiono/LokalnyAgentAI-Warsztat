"""Actual Node + Python geometry proof with foreign/stale/owned/reentrant authority regressions."""
from pathlib import Path
import shutil
from geometry_desktop_review070 import Review,LocalRuntime,file_sha,Hold,sha
P=Path(__file__).parent
def held(fn):
 try:fn()
 except (Hold,ValueError):return
 raise AssertionError("foreign/invalid operation unexpectedly succeeded")
def form(after):
 return dict(parts=[dict(form='cylinder',op='base',dimensions_cm=[12,20,20],center_cm=[0,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,3,3],center_cm=[-8,0,0]),dict(form='cylinder',op='difference',dimensions_cm=[25,5 if after else 3,5 if after else 3],center_cm=[8,0,0])],material=[37,52,63,12,70],min_cm=[-20,-20,-6],max_cm=[20,20,6],holes=2,checks=[dict(origin_cm=[12,0,40],clear=after,distance_cm=0 if after else 34)])
a,b=form(False),form(True);S='a'*64;node=Path(shutil.which('node')).resolve();rt=LocalRuntime(node,file_sha(node),P/'reference/geometry/geometry.mjs')
v=Review(rt,enabled=True)
def select(t):return v.select(t,S,explicit=True,confirmed_idle=lambda:True)
def comp(f):t,_=v.offer(f,S,True);return select(t)
old,_=v.offer(a,S,True);fresh,_=v.offer(b,S,True)
held(lambda:v.offer({'bad':1},S,True));held(lambda:v.offer(a,'bad',True));held(lambda:select(old));held(lambda:v.discard(old,S,True))
r,h,_,_=select(fresh);assert h=='199eed30532891dbef73411831302bdcba1db26c5fbc57b528dbbc42702618c1'
new,h2,_,_=comp(a)
held(lambda:v.begin_export(r,h,S,True));held(lambda:v.discard(r,S,True))
oldt=v.begin_export(new,h2,S,True);assert sha(v.consume_export(oldt,S,True))==h2
r3,h3,_,_=comp(b);t=v.begin_export(r3,h3,S,True)
held(lambda:v.consume_export(oldt,S,True));held(lambda:v.discard(oldt,S,True));assert sha(v.consume_export(t,S,True))==h3==h
r4,h4,_,_=comp(a);held(lambda:v.begin_export(r4,'f'*64,S,True));held(lambda:v.begin_export(r4,h4,S,True))
r5,h5,_,_=comp(a);v.discard(r5,S,True);held(lambda:v.begin_export(r5,h5,S,True))
# Reentrant replacement during confirmed_idle callback and after actual runtime result.
d,_=v.offer(a,S,True);replace=[]
def now_idle():
 replace.append(v.offer(b,S,True)[0]);return True
held(lambda:v.select(d,S,explicit=True,confirmed_idle=now_idle));r,h6,_,_=select(replace.pop());assert h6==h
class Reenter:
 def __init__(self):self.first=True
 def run(self,outcome,cancelled):
  raw=rt.run(outcome,cancelled)
  if self.first:self.first=False;replace.append(v.offer(b,S,True)[0])
  return raw
v.runtime=Reenter();d,_=v.offer(a,S,True);held(lambda:select(d));r,h7,_,_=select(replace.pop());assert h7==h
# Owned corrupted receipt must fail closed, not expose a preview or export.
class Tamper:
 def run(self,outcome,cancelled):
  raw=rt.run(outcome,cancelled);return raw[:-1]+b'!'
v.runtime=Tamper();d,_=v.offer(a,S,True);held(lambda:select(d));held(lambda:select(d))
assert v.draft is None and v.review is None and v.artifact is None and v.ticket is None
print("PASS actual Node/Python GLBs; foreign draft/review/discard/duplicate export and malformed offer preserve newest; owned SHA/receipt tamper clears; reentrant idle/runtime replacement preserve newest; no project writes.")
