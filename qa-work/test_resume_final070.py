from pathlib import Path
import tempfile,os
from fixtures070 import setup,state,READ,CRIT
from read_pilot070 import ReadPilot
from read_pilot_gui070 import typed
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/'project';p.mkdir();orig=setup(p);st,mem=state(p)
 try:
  pilot=ReadPilot(st,os.urandom(32),enabled=True);spec,selected=typed(st,READ,CRIT)
  preview=pilot.prepare(READ,CRIT,spec,selected,spec,explicit_event=True);flag=[False]
  def progress(e):
   if e['id']=='s6' and e['event']=='verified':flag[0]=True
  result=pilot.select(preview['token'],explicit_selection=True,progress=progress,cancelled=lambda:flag[0]);assert result['status']=='paused' and result['verified_count']==6 and result['criterion_met'] is None
  assert st.chat.history()[-1]['role']=='user'
  current=pilot.status(explicit_event=True);assert current['status']=='paused' and current['criterion_met'] is None and current['verified_count']==6
  events=[];r=pilot.resume(explicit_resume=True,progress=events.append);assert r['status']=='verified' and r['criterion_met'] is False and not events
  assert st.chat.history()[-1]['role']=='assistant' and len(st.chat.history())==2 and pilot.status(explicit_event=True)['status']=='verified'
  assert {x.name:x.read_bytes() for x in p.iterdir()}==orig
  print('PASS final completed checkpoint remains paused/unpublished until explicit resume, no new calls or duplicate chat, original unchanged')
 finally:mem.db.close()
