"""Research HOLD: feature-off local host read pilot. Never a model tool or HTTP route."""
import hashlib,hmac,secrets,threading,time,stat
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
  self.state=state;self.chat=state.chat;self.enabled=enabled;self.now=now;self.pending=None;self.health_operation=None;self.signal=threading.Event();self.gate=threading.RLock();self.busy=False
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
  if isinstance(x,dict) and 'health_final_sha074' in x:
   if mode!='exact_health074' or not isinstance(x['health_final_sha074'],str) or not c.HEX.fullmatch(x['health_final_sha074']):raise Hold('final receipt scope')
   fields=fields|{'health_final_sha074'}
  reviewing=isinstance(x,dict) and x.get('phase')=='review'
  if reviewing:
   fields=fields|{'review_started077','review_expires077','review_identity077'}
   if 'health_final_sha074' in x or type(x.get('review_started077')) is not int or type(x.get('review_expires077')) is not int or x['review_expires077']!=x['review_started077']+120 or not isinstance(x.get('review_identity077'),list):raise Hold('review scope')
  if not isinstance(x,dict) or not (set(x)==fields and mode is None or set(x)==fields|{'binding_mode'} and mode in ('fresh_criteria071','exact_health074')) or not isinstance(x['session'],str) or not c.ID.fullmatch(x['session']) or x['phase'] not in ('approved','revoked','review') or type(x['turn']) is not int or type(x['read_length']) is not int or not (x['read_length']==0 if mode in ('fresh_criteria071','exact_health074') else 1<=x['read_length']<=1600) or not all(isinstance(x[k],str) and c.HEX.fullmatch(x[k]) for k in ('project','request_sha','execution_sha')) or not isinstance(x['selected'],list) or not isinstance(x['spec'],dict):raise Hold('scope')
  return raw,x
 def save(self,raw,row):
  if not self.store().cas(raw,self.auth.seal(row)):raise Hold('scope conflict')
 def cancel(self):
  # No SQLite access on caller thread; controller checks between bounded reads.
  with self.gate:self.signal.set();self.health_operation=None
 def before_legacy_turn(self):
  if not self.enabled:return
  self.cancel();self.pending=None
  # In the owning thread, irrevocably revoke before ordinary chat/clear.
  # Corrupt/unavailable authentication fails closed for this pilot only;
  # legacy work must remain usable, no unsigned state adoption.
  try:
   raw,row=self.load()
   if row and row['phase']=='approved':self.save(raw,{**row,'phase':'revoked'})
   if row and row['phase']=='review':
    if not self.store().cas(raw, self.auth.seal({**self._review_approved(row),'phase':'revoked'})):raise Hold('review conflict')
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
 def prepare_health(self,body,*,explicit_event=False):
  self.require(explicit_event)
  if self.busy:raise Hold('busy')
  import health_read074 as h
  pack=h.compile_goal(self.chat,body,self.cancel)
  if not pack:raise Hold('Nierozstrzygnięty lokalny cel. Nie odczytałem plików.')
  p,reg,spec,selected=pack
  return self._accept(body,0,spec,selected,p,mode=h.MODE)
 def _accept(self,content,read_length,trusted_spec,selected,p,mode=None):
  import program_pilot_gui070,public_pilot_gui070
  program_pilot_gui070.revoke(self.chat,True)
  public_pilot_gui070.before_legacy_turn(self.state,True)
  self.before_legacy_turn()
  identity=self._review_identity(selected)
  started=self.now()
  if type(started) is not int:raise Hold('review clock')
  db=self.chat.db
  if db.in_transaction:raise Hold('busy transaction')
  db.execute('BEGIN IMMEDIATE')
  try:
   raw,old=self.load()
   if old and old['phase']!='revoked':raise Hold('active goal')
   turn=self.chat.add('user',content,commit=False)
   row={'session':secrets.token_hex(16),'turn':turn,'project':self.chat.project_key(),'request_sha':sha(content),'read_length':read_length,'spec':ctl.copy(trusted_spec),'selected':list(selected),'execution_sha':p['execution_sha'],'phase':'approved'}
   if mode is not None:row['binding_mode']=mode
   review={**row,'phase':'review','review_started077':started,'review_expires077':started+120,'review_identity077':identity}
   if self.current(row)[0]!=p or self._review_identity(selected)!=identity:raise Hold('review scope changed')
   sealed=self.auth.seal(review)
   if raw is None:updated=db.execute('INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)',(ACTIVE,sealed)).rowcount
   else:updated=db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(sealed,ACTIVE,raw)).rowcount
   if updated!=1:raise Hold('review conflict')
   db.commit()
  except BaseException:
   db.rollback();raise
  with self.gate:self.signal.clear()
  return self._review_offer(review,p,recovered=False)
 def _review_identity(self,selected):
  # Metadata only, never source contents or authority. Fresh capture follows explicit approval.
  import health_read074 as h
  from program_adapters import safe_path
  root=h.root_identity(self.chat)
  if root is None or not 1<=len(selected)<=6:raise Hold('review root')
  rows=[]
  for path in selected:
   st=safe_path(self.chat.s.w.root,path).stat(follow_symlinks=False)
   if not stat.S_ISREG(st.st_mode) or st.st_ino<=0:raise Hold('review file identity')
   rows.append([path,st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns])
  if root!=h.root_identity(self.chat):raise Hold('review root changed')
  return [root,rows]
 def _review_approved(self,row):
  return {**{k:v for k,v in row.items() if k not in ('review_started077','review_expires077','review_identity077')},'phase':'approved'}
 def _review_identity_matches(self,review,identity,*,recovered):
  saved=review['review_identity077']
  # A live review describes current paths, not a byte snapshot. Fresh,
  # explicitly approved capture remains unchanged. A recovered review is
  # deliberately stricter and always binds full original metadata.
  if recovered:return identity==saved
  return isinstance(saved,list) and len(saved)==2 and len(identity)==2 and identity[0]==saved[0] and isinstance(saved[1],list) and all(isinstance(x,list) and len(x)==6 for x in saved[1]) and [x[:3] for x in identity[1]]==[x[:3] for x in saved[1]]
 def _review_current(self,review,*,recovered=True):
  if not review or review['phase']!='review' or not review['review_started077']<=self.now()<=review['review_expires077'] or self.signal.is_set():raise Hold('expired or cancelled review')
  row=self._review_approved(review)
  # Same-history peer reviews can exist without a new chat row. Do not select
  # an old local review whilst another owned preview awaits explicit choice.
  import turn_frame_gui070
  peer=getattr(self.chat,'_program_pilot070',None)
  if getattr(peer,'pending',None) or turn_frame_gui070.review_pending(self.chat):raise Hold('another review owns the selection')
  # Verify project and original current user turn before inspecting any metadata.
  pair=self.current(row)
  if not self._review_identity_matches(review,self._review_identity(row['selected']),recovered=recovered):raise Hold('review source changed')
  if self.runstore(row).load() is not None:raise Hold('unexpected approval checkpoint')
  return row,pair
 def _review_offer(self,review,p,*,recovered):
  row=self._review_approved(review)
  token=self.auth.seal({'row':row,'expires':review['review_expires077'],'nonce077':secrets.token_hex(16),'review_mode077':'recovered' if recovered else 'live'})
  self.pending=(token,row)
  return {'status':'advisory_only','token':token,'plan':ctl.copy(p),'outcome':ctl.copy(row['spec']),'source_read':False,'saved':False}
 def recover_review(self,*,explicit_event=False):
  self.require(explicit_event)
  if self.busy:raise Hold('busy')
  raw,review=self.load()
  row,(p,reg)=self._review_current(review)
  if self.store().load()!=raw:raise Hold('review conflict')
  return self._review_offer(review,p,recovered=True)
 def current(self,row,allow_result=False):
  if row['phase']!='approved' or row['project']!=self.chat.project_key():raise Hold('stale scope')
  prev=self.chat.db.execute('SELECT role,content FROM chat_messages WHERE id=?',(row['turn'],)).fetchone()
  if not prev or prev[0]!='user' or sha(prev[1])!=row['request_sha']:raise Hold('stale request')
  latest=self.latest()
  if latest is None:raise Hold('missing turn')
  if 'health_final_sha074' in row:
   anchor=self.chat.last_anchor()
   if not allow_result or latest[0]!=row['turn']+1 or latest[1]!='assistant' or not isinstance(anchor,dict) or anchor.get('receipt_sha')!=row['health_final_sha074']:raise Hold('immutable final receipt')
  if latest[0]!=row['turn']:
   if not allow_result or latest[0]!=row['turn']+1 or latest[1]!='assistant':raise Hold('new turn')
   anchor=self.chat.last_anchor()
   if not isinstance(anchor,dict) or anchor.get('kind')!='local_read_pilot070' or anchor.get('session')!=row['session'] or anchor.get('execution_sha')!=row['execution_sha']:raise Hold('unrelated result')
  pos=row['read_length'];text=prev[1]
  if row.get('binding_mode')=='fresh_criteria071':
   if pos!=0:raise Hold('request mode')
   p,reg,spec,selected=bind_current(self.chat,text)
   if c.canonical(spec)!=c.canonical(row['spec']) or selected!=row['selected']:raise Hold('criteria changed')
  elif row.get('binding_mode')=='exact_health074':
   import health_read074 as h
   pack=h.compile_goal(self.chat,text,self.cancel)
   if not pack or pos!=0:raise Hold('health scope')
   p,reg,spec,selected=pack
   if spec!=row['spec'] or selected!=row['selected']:raise Hold('health identity')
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
  # Lock exact current SQLite owner and revalidate the unapproved record
  # before CAS; cancellation observed during validation must never be cleared.
  db=self.chat.db
  if db.in_transaction:raise Hold('busy transaction')
  db.execute('BEGIN IMMEDIATE')
  try:
   raw,old=self.load()
   mode=signed.get('review_mode077')
   if mode not in ('live','recovered'):raise Hold('review mode')
   recovered=mode=='recovered'
   approved,(p,reg)=self._review_current(old,recovered=recovered)
   if approved!=row:raise Hold('review identity')
   with self.gate:
    if self.signal.is_set() or cancelled() or self.store().load()!=raw or self.latest() is None or self.latest()[0]!=row['turn'] or self.latest()[1]!='user' or sha(self.latest()[2])!=row['request_sha'] or self.chat.project_key()!=row['project'] or self.now()>old['review_expires077']:raise Hold('selection superseded')
    if not self._review_identity_matches(old,self._review_identity(row['selected']),recovered=recovered) or self.signal.is_set() or cancelled():raise Hold('selection changed')
    updated=db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(self.auth.seal(row),ACTIVE,raw)).rowcount
    if updated!=1:raise Hold('scope conflict')
    db.execute("DELETE FROM chat_options WHERE name GLOB 'local_goal_pilot070_*'")
    db.commit()
  except BaseException:
   db.rollback();raise
  return self._run(row,p,reg,False,progress,cancelled)
 def resume(self,*,explicit_resume=False,progress=lambda _:None,cancelled=lambda:False):
  self.require(explicit_resume)
  if self.busy:raise Hold('busy')
  self.health_operation=None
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
    if self._health_is_pending(row,r):return self._health_preview(row,r)
    # Exact replay recovers from crash AFTER runner completion but BEFORE chat.
    self._publish(row,r,view)
    view['history']=self.chat.history()
    return view
  finally:self.busy=False
 def _health_is_pending(self,row,r):
  last=self.latest()
  return row.get('binding_mode')=='exact_health074' and 'health_final_sha074' not in row and r['phase']=='done' and any(x['status']!='verified' for x in r['steps']) and last is not None and last[0]==row['turn'] and last[1]=='user'
 def _health_preview(self,row,r):
  v=self._view(row,r,True)
  options=[{'id':x['id'],'path':path} for path,x in zip(row['selected'],r['steps']) if x['status'] in ('failed','inconclusive') and 1<=x['attempts']<2]
  return {**v,'status':'pending_partial','published':False,'answer':'Podgląd oczekujący na decyzję, nie końcowa odpowiedź.\n'+v['answer'],'retry_options':options,'history':self.chat.history()}
 def _health_pending_context(self):
  active,row=self.load()
  if not row or row.get('binding_mode')!='exact_health074':raise Hold('wrong mode')
  plan,reg=self.current(row,False)  # Original latest user only: never mutate published result.
  store=self.runstore(row);raw=store.load();r=ctl.read_state(raw,plan,reg,self.run_auth)
  if not self._health_is_pending(row,r):raise Hold('no pending partial')
  return active,row,plan,reg,store,raw,r
 def _health_eligible(self,r,action,step_id):
  if action in ('accept_partial','discard'):
   if step_id is not None:raise Hold('partial action')
   return None
  if action!='retry' or type(step_id) is not str:raise Hold('operation')
  found=[x for x in r['steps'] if x['id']==step_id]
  if len(found)!=1 or found[0]['status'] not in ('failed','inconclusive') or not 1<=found[0]['attempts']<2:raise Hold('ineligible retry')
  return found[0]
 def prepare_health_operation(self,action,step_id=None,*,explicit_event=False):
  self.require(explicit_event)
  if self.busy:raise Hold('busy')
  with self.gate:
   self.health_operation=None
   active,row,plan,reg,store,raw,r=self._health_pending_context()
   self._health_eligible(r,action,step_id)
   doc={'action':action,'step_id':step_id,'scope_sha':sha(active),'run_sha':sha(raw),'session':row['session'],'expires':self.now()+120,'nonce':secrets.token_hex(16)}
   token=self.auth.seal(doc);self.health_operation=(token,doc)
   return {'status':'advisory_only','source_read':False,'token':token,'receipt_sha':c.digest(r),'path':None if step_id is None else next(s['args']['path'] for s in plan['contract']['steps'] if s['id']==step_id)}
 def select_health_operation(self,token,*,explicit_selection=False,progress=lambda _:None,cancelled=lambda:False):
  self.require(explicit_selection)
  if self.busy:raise Hold('busy')
  with self.gate:
   pending=self.health_operation;self.health_operation=None
   if pending is None or type(token) is not str:raise Hold('no current operation')
   wanted,doc=pending
   if not hmac.compare_digest(token.encode(),wanted.encode()) or self.auth.open(token)!=doc or self.now()>doc['expires']:raise Hold('stale operation')
   active,row,plan,reg,store,raw,r=self._health_pending_context()
   if doc['scope_sha']!=sha(active) or doc['run_sha']!=sha(raw) or doc['session']!=row['session']:raise Hold('stale receipt')
   target=self._health_eligible(r,doc['action'],doc['step_id'])
   if doc['action']=='discard':
    if cancelled():raise Hold('cancelled')
    db=self.chat.db
    if db.in_transaction:raise Hold('busy discard')
    db.execute('BEGIN IMMEDIATE')
    try:
     again=self._health_pending_context()
     if again[0]!=active or again[5]!=raw:raise Hold('stale discard')
     n=db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=? AND EXISTS(SELECT 1 FROM chat_options WHERE name=? AND value=?)',(self.auth.seal({**row,'phase':'revoked'}),ACTIVE,active,store.key,raw)).rowcount
     if n!=1:raise Hold('discard conflict')
     db.commit()
    except BaseException:db.rollback();raise
    self.cancel()
    return {'status':'discarded','history':self.chat.history(),'published':False}
   if doc['action']=='accept_partial':
    if cancelled():raise Hold('cancelled')
    view=self._view(row,r,True)
    self._publish(row,r,view);view['history']=self.chat.history();return view
   if cancelled():raise Hold('cancelled')
   # Atomic existing run CAS against exact ACTIVE, exact original pending user,
   # and same authenticated receipt. No new table, key or hidden history.
   db=self.chat.db
   if db.in_transaction:raise Hold('busy retry')
   db.execute('BEGIN IMMEDIATE')
   try:
    again=self._health_pending_context()
    if again[0]!=active or again[1]!=row or again[2]!=plan or again[5]!=raw or again[6]!=r:raise Hold('stale retry')
    changed=ctl.copy(r)
    for x in changed['steps']:
     if x['id']==target['id']:x.update(status='ready',reason='',result=None,sha=None)
    changed['phase']='paused'
    n=db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=? AND EXISTS(SELECT 1 FROM chat_options WHERE name=? AND value=?)',(self.run_auth.seal(changed),store.key,raw,ACTIVE,active)).rowcount
    if n!=1:raise Hold('retry conflict')
    db.commit()
   except BaseException:db.rollback();raise
   self.signal.clear()
  return self._run(row,plan,reg,True,progress,cancelled)
 def _publish(self,row,r,view):
  # Existing chat row + anchor, same transaction as final scope/receipt check.
  # Do not let another host connection revoke between the check and result.
  import research_stop059
  research_stop059.before_save()
  db=self.chat.db
  if db.in_transaction:raise Hold('busy publication')
  db.execute('BEGIN IMMEDIATE')
  try:
   active,current=self.load()
   if current!=row or self.runstore(row).load()!=self.run_auth.seal(r):raise Hold('superseded publication')
   self.current(row,True)
   last=self.latest();anchor={'kind':'local_read_pilot070','project':row['project'],'session':row['session'],'execution_sha':row['execution_sha'],'receipt_sha':c.digest(r),'status':view['status']}
   if row.get('binding_mode')=='exact_health074' and 'health_final_sha074' in row and row['health_final_sha074']!=anchor['receipt_sha']:raise Hold('immutable final receipt')
   if last[0]==row['turn']:
    mid=self.chat.add('assistant',view['answer'],commit=False)
    db.execute('INSERT INTO chat_anchors VALUES(?,?)',(mid,c.canonical(anchor)))
   elif self.chat.last_anchor()!=anchor or last[2]!=view['answer']:raise Hold('stored presentation mismatch')
   if row.get('binding_mode')=='exact_health074' and 'health_final_sha074' not in row:
    # Same atomic publication transaction: deleting assistant/anchor alone
    # cannot reopen an explicitly finalized partial result.
    n=db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(self.auth.seal({**row,'health_final_sha074':anchor['receipt_sha']}),ACTIVE,active)).rowcount
    if n!=1:raise Hold('final scope conflict')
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
  if row.get('binding_mode')=='exact_health074':
   import datetime
   text='Odczyty historyczne z utrwalonych chwil pomiaru (nie potwierdzam aktualnych plików). '+('Wszystkie kroki mają odczyt.' if full else 'Nie potwierdziłem wszystkich kroków.')
   for path,step in zip(row['selected'],r['steps']):
    if step['status']!='verified':
     text+='\n'+path+' — niepotwierdzony';continue
    v=step['result']
    stamp=datetime.datetime.fromtimestamp(v['evidence']['captured_ns']/1e9,datetime.timezone.utc).isoformat()
    text+='\n'+path+' — '+stamp+' — '+v['message']
   if not full:text+='\nNiepotwierdzone kroki nie zostały automatycznie powtórzone.'
  elif full:text+='\nWarunki: '+str(sum(criteria))+' spełnionych, '+str(len(criteria)-sum(criteria))+' niespełnionych.'
  if not present:text='Wstrzymano. Potwierdzone kroki: '+str(len(verified))+'/'+str(len(steps))+'. Wznów jawnie, aby kontynuować.'
  return {'status':status,'session':row['session'],'execution_sha':row['execution_sha'],'receipt_sha':c.digest(r),'steps':steps,'verified_count':len(verified),'criterion_met':all(criteria) if present and full and criteria else None,'answer':text[:7900],'project_written':False,'network':False}
 def status(self,*,explicit_event=False):
  self.require(explicit_event);_,row=self.load()
  if row and row['phase']=='review':
   try:self._review_current(row);return {'status':'review_available','source_read':False}
   except (ValueError,OSError,TypeError,KeyError):return {'status':'review_unavailable','source_read':False}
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
   if self._health_is_pending(row,r):return self._health_preview(row,r)
  return self._view(row,r,False)
 def verified_receipt(self,*,explicit_event=False):
  """Private host adapter only. Freshly validated signed rows and current saved presentation.
  The consumer must independently re-read current source if using for new action.
  """
  self.require(explicit_event);_,row=self.load()
  if not row or row.get('binding_mode')=='exact_health074':raise Hold('no eligible method')
  p,reg=self.current(row,True);st=self.runstore(row);r=ctl.read_state(st.load(),p,reg,self.run_auth)
  if r['phase']!='done' or any(s['status']!='verified' for s in r['steps']):raise Hold('incomplete receipt')
  a=self.chat.last_anchor();last=self.latest();v=self._view(row,r,True)
  if not a or not last or last[0]!=row['turn']+1 or last[1]!='assistant' or last[2]!=v['answer'] or a!={'kind':'local_read_pilot070','project':row['project'],'session':row['session'],'execution_sha':row['execution_sha'],'receipt_sha':v['receipt_sha'],'status':'verified'}:raise Hold('unpresented receipt')
  return {'spec':ctl.copy(row['spec']),'scope':ctl.copy(row),'plan':ctl.copy(p),'result':ctl.copy(r),'receipt_sha':c.digest(r)}
