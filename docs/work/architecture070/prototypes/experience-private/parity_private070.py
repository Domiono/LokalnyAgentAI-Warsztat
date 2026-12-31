"""Actual ReadPilot Python signed current/ready scope + JVM adapter/provider proof."""
import os,tempfile,subprocess
from pathlib import Path
from test_experience_state070 import Tests
import goal_contract068 as c,controller070 as d
here=Path(__file__).parent.resolve()
test=Tests();test.setUp()
try:
 first=test.run_one(1);v=test.p.verified_receipt(explicit_event=True);_,row=test.p.load();p,reg=test.p.current(row,True)
 raw=test.p.runstore(row).load();active=test.p.store().load();turn=test.p.latest();current={'scope':active,'checkpoint':raw,'request':test.st.chat.db.execute('SELECT content FROM chat_messages WHERE id=?',(row['turn'],)).fetchone()[0],'answer':turn[2],'turn':row['turn'],'latest':turn[0],'anchor':test.st.chat.last_anchor(),'plan':p,'catalog':d.catalog(reg)}
 offer=test.u.offer();rid=test.u.learn(offer['challenge'],test.click('learn',offer['challenge']));assert rid
 bank=test.u.bank._raw();second=test.prepare(2);token,new=test.p.pending;p2,reg2=test.p.current(new)
 candidate={'token':token,'request':test.p.latest()[2],'turn':test.p.latest()[0],'plan':p2,'catalog':d.catalog(reg2)}
 summary=test.u.suggest();assert summary['receipt_id']==rid
 assert test.u.select(summary['challenge'],test.click('select',summary['challenge']))
 # Python test separate actual current selection continues with fresh proof, but Java gets original project bytes for the same signed first result.
 work=test.root.parent
 for n,key in [('host-checkpoint-key',test.key),('host-bank-key',test.bk)]:
  fd=os.open(work/n,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
  with os.fdopen(fd,'wb') as f:f.write(key)
 (work/'current.json').write_text(c.canonical(current),encoding='utf-8')
 (work/'candidate.json').write_text(c.canonical(candidate),encoding='utf-8')
 (work/'golden-state.json').write_text(c.canonical({'receipt':rid,'bank':bank,'result':v['result'],'offer':{k:x for k,x in offer.items() if k!='challenge'}}),encoding='utf-8')
 cp=os.pathsep.join((str(here/'classes'),str(here.parent/'experience-state/classes'),str(here.parent/'experience-ui/classes'),str(here.parent/'experience-bank-java/classes')))
 r=subprocess.run(['java','-cp',cp,'pl.localagent.ai.TestReadExperience070',str(work)],capture_output=True,text=True,timeout=40)
 assert r.returncode==0,(r.stdout,r.stderr)
 print(r.stdout,end='')
finally:test.tearDown()
