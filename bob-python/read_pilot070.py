"""Research HOLD: feature-off local host read pilot. Never a model tool or HTTP route."""
import hashlib,hmac,secrets,threading,time
import goal_contract068 as c,goal_acceptance069 as a,goal_flow068 as g
import controller070 as ctl,providers070 as providers,outcome070 as outcome
from auth070 import Auth

ACTIVE='local_goal_pilot_active070_HOLD'
DOMAIN=b'BobAI/read-pilot070/1\0'
RUN_DOMAIN=b'BobAI/read-pilot-run070/1\0'
def sha(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
class Hold(ValueError):pass

def bind(chat,read_goal,criteria_goal,spec,selected,advisory):
 """No dispatch. Independent host-accepted typed intent + actual parser agree."""
 if not g.valid_text(read_goal) or not g.valid_text(criteria_goal):raise Hold('private goal')
 if not isinstance(spec,dict) or spec.get('goal_sha')!=sha(read_goal+'\n'+criteria_goal) or spec.get('project')!=chat.project_key() or spec.get('outcome')!='compare':raise Hold('goal identity')
 # Exact existing goal language adapter supports only literal criteria here.
 # Scope callback checks the selected project and allowed lexical paths, never content.
 def scope(project,paths):return project==chat.project_key() and tuple(selected)==paths and all(g.lexical_path(x) for x in paths)
 prepared=outcome.prepare(spec,selected,advisory,scope)
 if prepared['status']!='ready':raise Hold('incomplete or conflicting typed outcome')
 rows=a.parse(criteria_goal)
 if not rows:raise Hold('criteria parser')
 obs={x['id']:x for x in spec['observations']}
 want=[]
 for rule in spec['criteria']:
  o=obs[rule['lhs']]
  if set(rule['rhs'])!={'literal'}:raise Hold('unsupported comparison RHS')
  want.append((o['path'],o['tool'],o['metric'],rule['relation'],tuple(rule['rhs']['literal'])))
 if sorted(want)!=sorted(x[:5] for x in rows):raise Hold('criteria disagree')
 pair=providers.prepare(chat,read_goal,criteria_goal)
 if not pair:raise Hold('unresolved actual provider')
 p,reg=pair;steps=p['contract']['steps'];read=[(s['args']['path'],s['tool']) for s in steps if s['tool']!='inspect_receipt']
 if len(set(read))!=len(read) or set(read)!={(o['path'],o['tool']) for o in obs.values()}:raise Hold('observation disagreement')
 checks=[(s['args']['path'],s['args']['source_tool'],s['args']['metric'],s['args']['op'],tuple(s['args']['values'])) for s in steps if s['tool']=='inspect_receipt']
 if sorted(checks)!=sorted(want) or not ctl.valid_plan(p,reg,p):raise Hold('provider mismatch')
 return p,reg

def bind_current(chat,body):
 """Exact single literal fresh criterion body accepted by host review only."""
 import fresh_criteria070 as f
 pair=f.compile_current(chat,body,explicit_fresh_host=True)
 if not pair:raise Hold('Podaj pełne warunki dla konkretnych plików. Nie odczytałem plików.')
 plan,reg=pair;contract=plan['contract'];obs=[];rules=[];selected=[]
 for step in contract['steps']:
  if step['tool']!='inspect_receipt':continue
  args=step['args'];sid='o'+str(len(obs)+1);path=args['path']
  obs.append({'id':sid,'path':path,'tool':args['source_tool'],'metric':args['metric']})
  rules.append({'lhs':sid,'relation':args['op'],'rhs':{'literal':args['values']}})
  if path not in selected:selected.append(path)
 spec={'goal_sha':contract['goal_sha'],'project':contract['project'],'outcome':'compare','observations':obs,'criteria':rules}
 if outcome.validate(spec,selected):raise Hold('incomplete typed criteria')
 return plan,reg,spec,selected

class ReadPilot:
 """Single owner State/SQLite worker. cancel() can signal any thread.
 The key is an explicit trusted host input; never generate/recover from DB.
 """
 def __init__(self,state,host_key=None,*,enabled=False,now=lambda:int(time.time())):
  if type(enabled) is not bool:raise Hold('flag')
  self.state=state;self.chat=state.chat;self.enabled=enabled;self.now=now;self.pending=None;self.signal=threading.Event();self.gate=threading.RLock();self.busy=False
  if enabled:
   if type(host_key) is not bytes or len(host_key)!=32:raise Hold('protected key required')
   self.auth=Auth(host_key,DOMAIN);self.run_auth=Auth(host_key,RUN_DOMAIN)
   if getattr(self.chat,'_read_pilot070',None) is not None:raise Hold('already attached')
   self.chat._read_pilot070=self
 def require(self,event=True):
  if self.enabled is not True or event is not True:raise Hold('feature disabled or no host event')
 def store(self):return ctl.Store(self.chat,self.auth,ACTIVE)
 def runstore(self,row):return ctl.Store(self.chat,self.run_auth,'local_goal_pilot070_'+row['session'])
 def latest(self):
  return self.chat.db.execute('SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
 def load(self):
  raw=self.store().load()
  if raw is None:return raw,None
  x=self.auth.open(raw)
  fields={'session','turn','project','request_sha','read_length','spec','selected','execution_sha','phase'}
  mode=x.get('binding_mode') if isinstance(x,dict) else None
  if not isinstance(x,dict) or not (set(x)==fields and mode is None or set(x)==fields|{'binding_mode'} and mode=='fresh_criteria071') or not isinstance(x['session'],str) or not c.ID.fullmatch(x['session']) or x['phase'] not in ('approved','revoked') or type(x['turn']) is not int or type(x['read_length']) is not int or not (x['read_length']==0 if mode=='fresh_criteria071' else 1<=x['read_length']<=1600) or not all(isinstance(x[k],str) and c.HEX.fullmatch(x[k]) for k in ('project','request_sha','execution_sha')) or not isinstance(x['selected'],list) or not isinstance(x['spec'],dict):raise Hold('scope')
  return raw,x
 def save(self,raw,row):
  if not self.store().cas(raw,self.auth.seal(row)):raise Hold('scope conflict')
 def cancel(self):
  # No SQLite access on caller thread; controller checks between bounded reads.
  with self.gate:self.signal.set()
 def before_legacy_turn(self):
  if not self.enabled:return
  self.cancel();self.pending=None
  # In the owning thread, irrevocably revoke before ordinary chat/clear.
  # Corrupt/unavailable authentication fails closed for this pilot only;
  # legacy work must remain usable, no unsigned state adoption.
  try:
   raw,row=self.load()
   if row and row['phase']=='approved':self.save(raw,{**row,'phase':'revoked'})
  except (ValueError,TypeError,KeyError):
   # Without an authentic row, a new turn may still revoke, never restore it.
   with self.chat.db:self.chat.db.execute('DELETE FROM chat_options WHERE name=?',(ACTIVE,))
 def legacy(self,name,data):
  # Exact original State path; patched ChatAgent.send/clear invokes revoke.
  return self.state.action(name,data)
 def prepare(self,read_goal,criteria_goal,trusted_spec,selected,advisory_spec,*,explicit_event=False):
  self.require(explicit_event)
  if self.busy:raise Hold('busy')
  # Validate BEFORE adding a conversation turn or replacing an active scope.
  p,reg=bind(self.chat,read_goal,criteria_goal,trusted_spec,selected,advisory_spec)
  return self._accept(read_goal+'\n'+criteria_goal,len(read_goal),trusted_spec,selected,p)
 def prepare_current(self,body,*,explicit_event=False):
  self.require(explicit_event)
  if self.busy:raise Hold('busy')
  p,reg,spec,selected=bind_current(self.chat,body)
  return self._accept(body,0,spec,selected,p,mode='fresh_criteria071')
 def _accept(self,content,read_length,trusted_spec,selected,p,mode=None):
  import program_pilot_gui070,public_pilot_gui070
  program_pilot_gui070.revoke(self.chat,True)
  public_pilot_gui070.before_legacy_turn(self.state,True)
  self.before_legacy_turn()
  turn=self.chat.add('user',content)
  row={'session':secrets.token_hex(16),'turn':turn,'project':self.chat.project_key(),'request_sha':sha(content),'read_length':read_length,'spec':ctl.copy(trusted_spec),'selected':list(selected),'execution_sha':p['execution_sha'],'phase':'approved'}
  if mode is not None:row['binding_mode']=mode
  token=self.auth.seal({'row':row,'expires':self.now()+120})
  self.pending=(token,row)
  return {'status':'advisory_only','token':token,'plan':ctl.copy(p),'outcome':ctl.copy(trusted_spec),'source_read':False,'saved':False}
 def current(self,row,allow_result=False):
  if row['phase']!='approved' or row['project']!=self.chat.project_key():raise Hold('stale scope')
  prev=self.chat.db.execute('SELECT role,content FROM chat_messages WHERE id=?',(row['turn'],)).fetchone()
  if not prev or prev[0]!='user' or sha(prev[1])!=row['request_sha']:raise Hold('stale request')
  latest=self.latest()
  if latest is None:raise Hold('missing turn')
  if latest[0]!=row['turn']:
   if not allow_result or latest[0]!=row['turn']+1 or latest[1]!='assistant':raise Hold('new turn')
   anchor=self.chat.last_anchor()
   if not isinstance(anchor,dict) or anchor.get('kind')!='local_read_pilot070' or anchor.get('session')!=row['session'] or anchor.get('execution_sha')!=row['execution_sha']:raise Hold('unrelated result')
  pos=row['read_length'];text=prev[1]
  if row.get('binding_mode')=='fresh_criteria071':
   if pos!=0:raise Hold('request mode')
   p,reg,spec,selected=bind_current(self.chat,text)
   if c.canonical(spec)!=c.canonical(row['spec']) or selected!=row['selected']:raise Hold('criteria changed')
  else:
   if text[pos:pos+1]!='\n':raise Hold('request split')
   p,reg=bind(self.chat,text[:pos],text[pos+1:],row['spec'],row['selected'],row['spec'])
  if p['execution_sha']!=row['execution_sha']:raise Hold('plan changed')
  return p,reg
 def select(self,token,*,explicit_selection=False,progress=lambda _:None,cancelled=lambda:False):
  self.require(explicit_selection)
  if self.busy or not self.pending:raise Hold('no current host selection')
  wanted,row=self.pending
  self.pending=None
  signed=self.auth.open(token)
  if not hmac.compare_digest(token.encode('utf-8'),wanted.encode('utf-8')) or signed.get('row')!=row or self.now()>signed.get('expires',0):raise Hold('stale selection')
  p,reg=self.current(row);raw,old=self.load()
  if old and old['phase']!='revoked':raise Hold('active goal')
  with self.gate:self.signal.clear()
  # Replace scope atomically with bounded pilot-only checkpoint cleanup;
  # previous ordinary chat evidence remains untouched.
  with self.chat.db:
   if raw is None:
    updated=self.chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(ACTIVE,self.auth.seal(row))).rowcount
   else:
    updated=self.chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(self.auth.seal(row),ACTIVE,raw)).rowcount
   if updated!=1:raise Hold('scope conflict')
   self.chat.db.execute("DELETE FROM chat_options WHERE name GLOB 'local_goal_pilot070_*'")
  return self._run(row,p,reg,False,progress,cancelled)
 def resume(self,*,explicit_resume=False,progress=lambda _:None,cancelled=lambda:False):
  self.require(explicit_resume)
  if self.busy:raise Hold('busy')
  _,row=self.load()
  if not row:raise Hold('no saved approval')
  p,reg=self.current(row,True)
  with self.gate:self.signal.clear()
  return self._run(row,p,reg,self.runstore(row).load() is not None,progress,cancelled)
 def _run(self,row,p,reg,resume,progress,cancelled):
  self.busy=True
  try:
   def stopped():return self.signal.is_set() or cancelled()
   st=self.runstore(row)
   r=ctl.run(p,reg,st,expected=p,resume=resume,cancelled=stopped,progress=progress)
   # Do not publish a stale completion if new ingress/cancel signals before publication.
   with self.gate:
    _,cur=self.load()
    if cur!=row:raise Hold('superseded')
    if r['phase']!='done' or stopped():return self._view(row,r,False)
    p2,reg2=self.current(row,True)
    verified=ctl.read_state(st.load(),p2,reg2,self.run_auth)
    if verified!=r:raise Hold('receipt changed')
    view=self._view(row,r,True)
    # Exact replay recovers from crash AFTER runner completion but BEFORE chat.
    self._publish(row,r,view)
    view['history']=self.chat.history()
    return view
  finally:self.busy=False
 def _publish(self,row,r,view):
  # Existing chat row + anchor, same transaction as final scope/receipt check.
  # Do not let another host connection revoke between the check and result.
  import research_stop059
  research_stop059.before_save()
  db=self.chat.db
  if db.in_transaction:raise Hold('busy publication')
  db.execute('BEGIN IMMEDIATE')
  try:
   _,current=self.load()
   if current!=row or self.runstore(row).load()!=self.run_auth.seal(r):raise Hold('superseded publication')
   self.current(row,True)
   last=self.latest();anchor={'kind':'local_read_pilot070','project':row['project'],'session':row['session'],'execution_sha':row['execution_sha'],'receipt_sha':c.digest(r),'status':view['status']}
   if last[0]==row['turn']:
    mid=self.chat.add('assistant',view['answer'],commit=False)
    db.execute('INSERT INTO chat_anchors VALUES(?,?)',(mid,c.canonical(anchor)))
   elif self.chat.last_anchor()!=anchor or last[2]!=view['answer']:raise Hold('stored presentation mismatch')
   db.commit()
  except BaseException:
   db.rollback();raise
 def _view(self,row,r,present):
  steps=[{'id':s['id'],'status':s['status'],'attempt':s['attempts'],'reason':s['reason']} for s in r['steps']]
  verified=[s['result'] for s in r['steps'] if s['status']=='verified']
  full=r['phase']=='done' and len(verified)==len(steps)
  criteria=[v['evidence']['criterion_met'] for v in verified if 'criterion_met'in v['evidence']]
  status=('verified' if full else 'inconclusive') if present else 'paused'
  summary='Wynik lokalnych pomiarów (stan z chwili odczytu). ' if full else 'Nie potwierdziłem wszystkich kroków. '
  text=summary+'\n'+'\n'.join(v['message'] for v in verified)
  if full:text+='\nWarunki: '+str(sum(criteria))+' spełnionych, '+str(len(criteria)-sum(criteria))+' niespełnionych.'
  if not present:text='Wstrzymano. Potwierdzone kroki: '+str(len(verified))+'/'+str(len(steps))+'. Wznów jawnie, aby kontynuować.'
  return {'status':status,'session':row['session'],'execution_sha':row['execution_sha'],'receipt_sha':c.digest(r),'steps':steps,'verified_count':len(verified),'criterion_met':all(criteria) if present and full and criteria else None,'answer':text[:7900],'project_written':False,'network':False}
 def status(self,*,explicit_event=False):
  self.require(explicit_event);_,row=self.load()
  if not row or row['phase']!='approved':return {'status':'inactive'}
  p,reg=self.current(row,True);st=self.runstore(row);raw=st.load()
  if raw is None:return {'status':'approved','session':row['session'],'project_written':False}
  r=ctl.read_state(raw,p,reg,self.run_auth)
  # A completed checkpoint is not a published chat result (pause/crash can
  # occur after the last receipt). Only reveal the completed answer after
  # exact authenticated presentation is present in the current conversation.
  if r['phase']=='done':
   view=self._view(row,r,True);last=self.latest();anchor=self.chat.last_anchor()
   expected={'kind':'local_read_pilot070','project':row['project'],'session':row['session'],'execution_sha':row['execution_sha'],'receipt_sha':view['receipt_sha'],'status':view['status']}
   if last and last[0]==row['turn']+1 and last[1]=='assistant' and last[2]==view['answer'] and anchor==expected:return view
  return self._view(row,r,False)
 def verified_receipt(self,*,explicit_event=False):
  """Private host adapter only. Freshly validated signed rows and current saved presentation.
  The consumer must independently re-read current source if using for new action.
  """
  self.require(explicit_event);_,row=self.load()
  if not row:raise Hold('no active')
  p,reg=self.current(row,True);st=self.runstore(row);r=ctl.read_state(st.load(),p,reg,self.run_auth)
  if r['phase']!='done' or any(s['status']!='verified' for s in r['steps']):raise Hold('incomplete receipt')
  a=self.chat.last_anchor();last=self.latest();v=self._view(row,r,True)
  if not a or not last or last[0]!=row['turn']+1 or last[1]!='assistant' or last[2]!=v['answer'] or a!={'kind':'local_read_pilot070','project':row['project'],'session':row['session'],'execution_sha':row['execution_sha'],'receipt_sha':v['receipt_sha'],'status':'verified'}:raise Hold('unpresented receipt')
  return {'spec':ctl.copy(row['spec']),'scope':ctl.copy(row),'plan':ctl.copy(p),'result':ctl.copy(r),'receipt_sha':c.digest(r)}
