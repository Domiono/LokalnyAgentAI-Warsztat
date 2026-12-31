import os,tempfile,dataclasses
from pathlib import Path
from fixtures070 import setup,state,READ,CRIT
import controller070 as ctl,providers070
from auth070 import Auth
with tempfile.TemporaryDirectory() as td:
 pth=Path(td)/'project';pth.mkdir();originals=setup(pth);st,mem=state(pth)
 try:
  plan,reg=providers070.prepare(st.chat,READ,CRIT);tool=plan['contract']['steps'][0]['tool'];old=reg[tool];calls=[];cancel=[False]
  def call(s,d):
   x=old.call(s,d);calls.append(s['id']);cancel[0]=True;return x
  reg[tool]=dataclasses.replace(old,call=call)
  store=ctl.Store(st.chat,Auth(os.urandom(32)))
  first=ctl.run(plan,reg,store,expected=plan,cancelled=lambda:cancel[0]);initial=first['steps'][0]['status'];cancel[0]=False
  def resume_call(s,d):calls.append(s['id']);return old.call(s,d)
  reg[tool]=dataclasses.replace(old,call=resume_call)
  result=ctl.run(plan,reg,store,expected=plan,resume=True)
  assert all(x['status']=='verified' for x in result['steps'])
  assert {x.name:x.read_bytes() for x in pth.iterdir()}==originals
  print('first=',initial,'actual provider calls for first step=',calls.count(plan['contract']['steps'][0]['id']),'phase=',result['phase'])
  assert initial=='verified' and calls.count(plan['contract']['steps'][0]['id'])==1,'completed local read was discarded/replayed'
 finally:mem.db.close()
