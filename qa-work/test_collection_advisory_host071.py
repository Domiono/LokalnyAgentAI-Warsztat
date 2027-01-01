"""Actual State/host with synthetic model transport; not real natural inference."""
import os,tempfile,sys,json,copy,hashlib,contextlib,sqlite3
from pathlib import Path
from collection_advisory_cases071 import COL_TEXT,DOC_TEXT,COL_FORM,collection,document,cases,SELECTED
import program_advisory071 as advisory,program_backend071 as backend
from agent import Workspace,Memory
from gui import State
from program_pilot_gui070 import action,pilot
from collection_program071 import inspect_built
class SyntheticModel:
 def __init__(self):self.ready=False;self.answer=None;self.calls=[];self.oncall=None
 def is_ready(self):return self.ready
 def complete(self,messages,tools):
  assert len(messages)==2 and messages[0]['role']=='system' and messages[1]['role']=='user' and tools==[]
  from turn_ceiling071 import permits,Effect
  assert not permits(Effect.REMOTE) and not permits(Effect.PUBLIC_READ)
  self.calls.append(messages)
  if self.oncall:self.oncall()
  return {'content':json.dumps({'name':'final','arguments':{'text':json.dumps(self.answer,ensure_ascii=False)}})}
def hold(f):
 try:f()
 except (ValueError,TypeError,KeyError):return
 raise AssertionError('not held')
def main():
 for profile,objective,response,ok in cases():
  raw=json.dumps(response,ensure_ascii=False)
  if ok:assert advisory.validate(raw,profile,objective,SELECTED[profile])[0]==response['graph']
  else:hold(lambda:advisory.validate(raw,profile,objective,SELECTED[profile]))
 hold(lambda:advisory.validate(json.dumps(collection(),ensure_ascii=False),'collection',COL_TEXT,['where','sum']))
 hold(lambda:advisory.validate('{"graph":{},"graph":{},"evidence":[]}','collection',COL_TEXT,SELECTED['collection']))
 with tempfile.TemporaryDirectory() as td:
  w=Path(td).resolve();os.environ['HOME']=str(w);os.environ['USERPROFILE']=str(w);os.environ['LOCALAPPDATA']=str(w);project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'unrelated private synthetic project');db=w/'memory.db';key=os.urandom(32)
  model=SyntheticModel()
  def state(pr=project,k=key):
   m=Memory(str(db));s=State(Workspace(pr),m,model);s._program070_host_key_provider=lambda *x:k;return s
  s=state()
  def call(n,d={}):return s.action('pilot070_program_'+n,d)
  assert call('status')=={'enabled':False,'saved':[]}
  hold(lambda:call('prepare',{'objective':COL_TEXT,'profile':'collection','operations':SELECTED['collection']}))
  assert call('enable',{'confirmation':True})['enabled']
  for profile,text in [('collection',COL_TEXT),('documents',DOC_TEXT)]:assert call('prepare',{'objective':text,'profile':profile,'operations':SELECTED[profile]})['status']=='clarify'
  assert not model.calls and not call('status')['saved']
  # Same trusted manual host route: no fake model call, source not saved until keep.
  plan=call('manual',{'objective':COL_TEXT,'form':COL_FORM});assert plan['status']=='advisory_only'
  p=pilot(s);owned=p.pending
  model.ready=True;bad=collection();bad['evidence'][1]['quote']='Rejestr przeglądów';model.answer=bad
  assert call('prepare',{'objective':COL_TEXT,'profile':'collection','operations':SELECTED['collection']})['status']=='clarify'
  assert p.pending is owned and p.pending[2]==plan['token']
  # Synthetic transport changes scope during inference. Earlier valid owner must not be overwritten.
  model.answer=collection();model.oncall=lambda:setattr(s.chat,'browser_epoch068',s.chat.browser_epoch068+1)
  hold(lambda:call('prepare',{'objective':COL_TEXT,'profile':'collection','operations':SELECTED['collection']}));assert p.pending is owned
  model.oncall=None
  for profile,objective,answer in [('documents',DOC_TEXT,document()),('collection',COL_TEXT,collection())]:
   model.answer=answer;plan=call('prepare',{'objective':objective,'profile':profile,'operations':SELECTED[profile]});assert plan['status']=='advisory_only' and 'nie dowodzą poprawności zamiaru' in plan['preview'] and objective in plan['preview'];assert not call('status')['saved']
   assert model.calls[-1][1]['content']==objective and 'unrelated private synthetic' not in json.dumps(model.calls[-1])
   review=call('select',{'token':plan['token'],'graph_sha':plan['graph_sha'],'confirmation':True});assert review['saved'] is False
   hold(lambda:call('keep',{'token':review['token'],'source_sha':review['source_sha'],'confirmation':False}))
   if profile=='documents':
    call('discard',{'token':review['token'],'confirmation':True});hold(lambda:call('keep',{'token':review['token'],'source_sha':review['source_sha'],'confirmation':True}))
   else:
    kept=call('keep',{'token':review['token'],'source_sha':review['source_sha'],'confirmation':True});assert kept['anchor']['kind']=='collection_flow071' and kept['executed'] is False and kept['project_written'] is False
  mid=kept['id'];raw=pilot(s).saved_source(mid,explicit_event=True);assert backend.source_goal(raw)==collection()['graph']
  assert call('status')['saved']==[mid]
  hold(lambda:s.chat.download_archive066(mid));
  from program_pilot_gui070 import build
  hold(lambda:build(s,{'id':mid,'confirmation':False}))
  built=pilot(s).build_saved(mid,explicit_build=True);assert built['apk_ready'] and not built['installed'] and not built['device_tested']
  verified=inspect_built(built['archive'],raw);assert verified and verified[1]['permissions']==[]
  s.m.db.close()
  for pr,k,ok in [(project,key,True),(project,os.urandom(32),False),(w/'other',key,False)]:
   pr.mkdir(exist_ok=True);s=state(pr,k)
   try:
    if ok:assert pilot(s).saved_source(mid,explicit_event=True)==raw
    else:hold(lambda:pilot(s).saved_source(mid,explicit_event=True))
   finally:s.m.db.close()
  assert {x.name:x.read_bytes() for x in project.iterdir()}=={'original.txt':b'unrelated private synthetic project'}
 print('PASS 10 fixture advisory parser cases, no-model fallback, exact named quote guard, no project data in model transport, stale scope HOLD and previous owner retained, shared explicit manual/model review/keep/discard, real collection SDK proof, restart/wrong key/project; no real inference',flush=True)
if __name__=='__main__':main()
