"""Feature-OFF host conversation binding. No model invocation, tools or legacy dispatch.
A selected new read can open the existing typed ReadPilot preview; only that pilot's
separate explicit selection actually reads. Historical evidence is not refreshed.
"""
import secrets,time,hmac
from auth070 import Auth
import controller070 as ctl, goal_contract068 as c
from read_pilot070 import Hold,sha,ACTIVE
import goal_flow068 as goals

KEY='conversation_frame070_HOLD'
DOMAIN=b'BobAI/conversation-frame070/1\0'
CHOICES=('new','continue','retry','cancel')
LABELS={'new':'Nowe zadanie','continue':'Pokaż poprzedni potwierdzony wynik','retry':'Wróć do przerwanego polecenia','cancel':'Anuluj'}
QUESTIONS={'signed_local_read':'Nowe zadanie czy poprzedni potwierdzony wynik?', 'signed_local_program':'Nowe zadanie czy poprzednio zweryfikowane źródła?', 'interrupted_draft':'Nowe zadanie czy wracamy do przerwanego polecenia?', 'unbound':'Nie mam potwierdzonego wyniku do kontynuacji. Zaczynamy nowe zadanie?'}

class TurnFrame:
 def __init__(self,state,pilot,key=None,*,enabled=False,now=lambda:int(time.time()),program_owner=None):
  self.state=state;self.chat=state.chat;self.pilot=pilot;self.enabled=enabled;self.now=now;self.program=program_owner
  if enabled is True:
   if pilot.chat is not self.chat or pilot.enabled is not True:raise Hold('scope owner')
   if program_owner is not None:
    from program_pilot070 import ProgramPilot070
    if not isinstance(program_owner,ProgramPilot070) or program_owner.chat is not self.chat or program_owner.enabled is not True:raise Hold('program scope owner')
   self.auth=Auth(key,DOMAIN);self.store=ctl.Store(self.chat,self.auth,KEY)
 def require(self,event):
  if self.enabled is not True or event is not True:raise Hold('no explicit host event')
  if self.pilot.busy:raise Hold('wait for active worker or use existing stop control')
 def latest(self):
  v=self.chat.db.execute('SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
  return None if v is None else list(v)
 def context(self):
  """Obtains actual exact signed read receipt only; no source content read.
  Legacy anchors, public capture-only and unknown program types are not proof. Optional exact saved_source is a source-only receipt.
  """
  last=self.latest();anchor=self.chat.last_anchor() if last else None
  origin={'mid':last[0] if last else 0,'row_sha':c.digest(last),'anchor_sha':c.digest(anchor)}
  if last and last[1]=='assistant' and isinstance(anchor,dict) and anchor.get('kind')=='local_read_pilot070':
   try:
    rec=self.pilot.verified_receipt(explicit_event=True)
    if rec['scope']['project']!=self.chat.project_key() or rec['receipt_sha']!=anchor.get('receipt_sha'):raise Hold('receipt scope')
    return origin,{'kind':'signed_local_read','receipt_sha':rec['receipt_sha'],'session':rec['scope']['session'],'execution_sha':rec['plan']['execution_sha']},last[2]
   except (ValueError,TypeError,KeyError):pass
  if self.program is not None and last and last[1]=='assistant' and isinstance(anchor,dict) and anchor.get('kind')=='flow_program070':
   try:
    import flow_program070 as program
    raw=self.program.saved_source(last[0],explicit_event=True)
    spec=program.source_goal(raw)
    if anchor!=program.anchor(raw,'source_ready') or last[2]!=program.message(spec):raise Hold('program presentation')
    return origin,{'kind':'signed_local_program','source_sha':program.digest(raw),'mid':last[0]},last[2]
   except (ValueError,TypeError,KeyError):pass
  # The prior user turn is a draft, not proof of any action or answer.
  if last and (last[1]=='user' or last[1]=='assistant' and isinstance(anchor,dict) and anchor.get('kind')=='interrupted_generation'):
   if last[1]=='user':user=last
   else:
    v=self.chat.db.execute('SELECT id,role,content FROM chat_messages WHERE id<? ORDER BY id DESC LIMIT 1',(last[0],)).fetchone()
    user=list(v) if v else None
   if user and user[1]=='user' and goals.valid_text(user[2]):
    return origin,{'kind':'interrupted_draft','user_mid':user[0],'user_sha':sha(user[2])},user[2]
  return origin,{'kind':'unbound'},None
 def load(self):
  raw=self.store.load()
  if raw is None:return raw,None
  x=self.auth.open(raw)
  if set(x)!={'version','id','project','draft_sha','origin','binding','phase','chosen','expires'} or x['version']!=1 or x['phase'] not in ('offered','new_selected','consumed','cancelled') or not isinstance(x['id'],str) or not c.ID.fullmatch(x['id']) or type(x['expires']) is not int or not isinstance(x['binding'],dict) or not isinstance(x['origin'],dict):raise Hold('frame format')
  return raw,x
 def current(self,row,draft):
  if not goals.valid_text(draft) or row['draft_sha']!=sha(draft) or row['project']!=self.chat.project_key() or self.now()>row['expires']:raise Hold('current request changed')
  origin,binding,payload=self.context()
  if row['origin']!=origin or row['binding']!=binding:raise Hold('conversation scope changed')
  return payload
 def offer(self,draft,*,explicit_event=False):
  self.require(explicit_event)
  if not goals.valid_text(draft):raise Hold('invalid/private draft')
  # Validate actual current scope before writing only purpose-limited metadata.
  origin,binding,_=self.context()
  raw,_=self.load()
  row={'version':1,'id':secrets.token_hex(16),'project':self.chat.project_key(),'draft_sha':sha(draft),'origin':origin,'binding':binding,'phase':'offered','chosen':None,'expires':self.now()+300}
  if not self.store.cas(raw,self.auth.seal(row)):raise Hold('frame conflict')
  return self.view(row)
 def view(self,row):
  opts=['new']
  if row['binding']['kind'] in ('signed_local_read','signed_local_program'):opts.append('continue')
  if row['binding']['kind']=='interrupted_draft':opts.append('retry')
  opts.append('cancel')
  return {'status':row['phase'],'token':row['id'],'question':QUESTIONS[row['binding']['kind']],'choices':[{'id':k,'label':LABELS[k]} for k in opts],'binding':row['binding']['kind'],'source_read':False,'network':False}
 def restore(self,draft,*,explicit_event=False):
  self.require(explicit_event);_,row=self.load()
  if row is None or row['phase'] not in ('offered','new_selected'):raise Hold('no pending clarification')
  self.current(row,draft)
  if row['phase']=='new_selected':return {'status':'new_selected','token':row['id'],'draft':draft,'performed':False,'source_read':False,'network':False}
  return self.view(row)
 def retire_read(self,raw,row,update,draft):
  """One transaction: accepted new/cancel frame + prior read approval revoke.
  No old operation can later resume after a crash between these two updates.
  Other pilot owners are intentionally not mounted here.
  """
  if row['binding']['kind']!='signed_local_read':raise Hold('unrelated read owner')
  db=self.chat.db
  if db.in_transaction:raise Hold('busy transaction')
  db.execute('BEGIN IMMEDIATE')
  try:
   if self.store.load()!=raw:raise Hold('concurrent choice')
   self.current(row,draft)
   previous,active=self.pilot.load()
   if not active or active['phase']!='approved' or active['session']!=row['binding']['session']:raise Hold('scope conflict')
   new=self.pilot.auth.seal({**active,'phase':'revoked'})
   if db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(new,ACTIVE,previous)).rowcount!=1:raise Hold('scope conflict')
   origin,binding,_=self.context()
   if origin!=row['origin']:raise Hold('stale conversation')
   update={**update,'binding':binding}
   if db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(self.auth.seal(update),KEY,raw)).rowcount!=1:raise Hold('concurrent choice')
   db.commit();self.pilot.cancel();self.pilot.pending=None;return update
  except BaseException:
   db.rollback();raise
 def choose(self,token,draft,choice,*,explicit_choice=False):
  self.require(explicit_choice)
  raw,row=self.load()
  if row is None or row['phase']!='offered' or not isinstance(token,str) or not hmac.compare_digest(token,row['id']) or choice not in CHOICES:raise Hold('stale choice')
  payload=self.current(row,draft)
  if choice=='continue' and row['binding']['kind'] not in ('signed_local_read','signed_local_program') or choice=='retry' and row['binding']['kind']!='interrupted_draft':raise Hold('missing verified reference')
  # Cancel/retry/continue consume one event; new can only open a typed preview.
  phase='cancelled' if choice=='cancel' else 'new_selected' if choice=='new' else 'consumed'
  update={**row,'phase':phase,'chosen':choice}
  if choice in ('new','cancel') and row['binding']['kind']=='signed_local_read':update=self.retire_read(raw,row,update,draft)
  elif not self.store.cas(raw,self.auth.seal(update)):raise Hold('concurrent choice')
  # Revalidate after the CAS before exposing exact original historical data.
  self.current(update,draft)
  base={'source_read':False,'network':False,'performed':False,'token':row['id']}
  if choice=='continue':
   if row['binding']['kind']=='signed_local_program':return {**base,'status':'historical_evidence','source_sha':row['binding']['source_sha'],'answer':'Poprzednio zweryfikowane źródła (nie budowałem ani nie uruchamiałem programu):\n'+payload}
   return {**base,'status':'historical_evidence','receipt_sha':row['binding']['receipt_sha'],'answer':'Poprzedni potwierdzony wynik (nie sprawdzałem go ponownie):\n'+payload}
  if choice=='retry':return {**base,'status':'retry_draft','draft':payload,'note':'Polecenie do ponownego wysłania; nie zostało wykonane.'}
  if choice=='new':return {**base,'status':'new_draft','draft':draft,'note':'Nowe zadanie; wybierz albo doprecyzuj działanie. Niczego jeszcze nie wykonałem.'}
  # Cancellation atomically retired previous read approval.
  return {**base,'status':'cancelled'}
 def prepare_read(self,token,draft,criteria,trusted_spec,selected,advisory_spec,*,explicit_event=False):
  self.require(explicit_event)
  raw,row=self.load()
  if row is None or row['phase']!='new_selected' or not isinstance(token,str) or not hmac.compare_digest(token,row['id']):raise Hold('no new selected scope')
  self.current(row,draft)
  # Host validation only, then existing independently verified preview.
  from read_pilot070 import bind
  bind(self.chat,draft,criteria,trusted_spec,selected,advisory_spec)
  if not self.store.cas(raw,self.auth.seal({**row,'phase':'consumed'})):raise Hold('concurrent preview')
  self.current(row,draft)
  # This is NOT execution; the returned independent ReadPilot token must be
  # explicitly selected, and only its exact validated tools are available.
  return self.pilot.prepare(draft,criteria,trusted_spec,selected,advisory_spec,explicit_event=True)
