import os,tempfile,dataclasses
from pathlib import Path
from fixtures070 import setup,state,READ,CRIT
import controller070 as ctl, providers070
from auth070 import Auth
class AbruptStop(BaseException):pass
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/'project';p.mkdir();orig=setup(p);st,mem=state(p)
 try:
  plan,reg=providers070.prepare(st.chat,READ,CRIT);real=reg['inspect_receipt'];calls=[];first=[None]
  def interrupted(s,d):
   actual=real.call(s,d);calls.append(s['id']);first[0]=s['id'];assert actual['status']=='verified';raise AbruptStop()
  reg['inspect_receipt']=dataclasses.replace(real,call=interrupted);store=ctl.Store(st.chat,Auth(os.urandom(32)))
  try:ctl.run(plan,reg,store,expected=plan);raise AssertionError('not interrupted')
  except AbruptStop:pass
  def resume(s,d):calls.append(s['id']);return real.call(s,d)
  reg['inspect_receipt']=dataclasses.replace(real,call=resume)
  r=ctl.run(plan,reg,store,expected=plan,resume=True);row=next(x for x in r['steps'] if x['id']==first[0]);assert row['status']=='blocked' and row['reason']=='interrupted_unconfirmed' and calls.count(first[0])==1 and row['result'] is None
  assert r['phase']=='done' and sum(x['status']=='verified' for x in r['steps'])==5
  assert {x.name:x.read_bytes() for x in p.iterdir()}==orig
  print('PASS unknown interrupted non-retryable criterion held; other five independent steps verified, zero replay of interrupted one')
 finally:mem.db.close()
