"""Feature-off trusted UI bridge for direct public capture. No model or generic runner route."""
from dataclasses import dataclass
import hmac,secrets
from public_state_pilot070 import PublicReadPilot,Binding,ACTIVE,authorize_goal
from coordinator070 import HostGoal,Criterion,goal_record
from public_evidence070 import digest,require
from auth070 import Auth
from personal_memory import sensitive
from project_read import scrub
from natural_chat import fold
import goal_public_research068 as old
import direct_compare055
FLAG='public_capture_opt_in070'
SCOPE='public_capture_scope070_HOLD'
DOMAIN=b'BobAI/public-ui-scope070/1\0'
KEY_PURPOSE=b'BobAI/public-capture070/protected-key/1\0'

def setting(state,name):
 r=state.chat.db.execute('SELECT value FROM chat_options WHERE name=?',(name,)).fetchone()
 return r[0] if r else None
def retained(state):return setting(state,SCOPE) is not None or setting(state,ACTIVE) is not None
def flag(state):return setting(state,FLAG)
def key_for(state,explicit=False):
 # Private process-owned injection only in the synthetic harness; no HTTP field.
 factory=getattr(state,'_public070_host_key_provider',None)
 if factory is not None:return factory(explicit and flag(state) is None,retained(state))
 from private_experience070 import ProtectedStore,_open,_private_root
 store=ProtectedStore();store.purpose=KEY_PURPOSE;store.db=_open(_private_root(),'public-capture.sqlite')
 try:
  if store.status()=='enabled':return store.key()
  if explicit and flag(state) is None and not retained(state) and store.opt_in(explicit=True,retained_scope=False):return store.key()
  raise ValueError('Nie potwierdziłem prywatnego klucza publicznego odczytu.')
 finally:store.close()
def safe_text(v,limit):
 require(type(v)is str and len(v)<=limit and not any(ord(c)<32 for c in v) and not sensitive(v) and scrub(v)==v and old.VETO.search(fold(v)) is None)
 return v.strip()
def typed(state,data):
 require(set(data)=={'url_a','url_b','topic','phrase','measure_before','measure_unit','measure_after'})
 a=safe_text(data['url_a'],550);b=safe_text(data['url_b'],550);topic=safe_text(data['topic'],200)
 phrase=safe_text(data['phrase'],260);before=safe_text(data['measure_before'],260);unit=safe_text(data['measure_unit'],10);after=safe_text(data['measure_after'],260)
 # Exact authored spaces matter for numeric context; user selects a typed criterion,
 # not a model guessed unit. Normalize edges by adding the explicit separator.
 cs=[]
 if phrase:cs.append(Criterion('fragment','literal',(phrase,)))
 if before or unit or after:
  require(unit in ('KiB','MiB','GiB','KB','MB','GB','TB','MHz','GHz','Hz','fps','FPS','ms','s','kg','km','zł','PLN','%') and (before or after))
  cs.append(Criterion('wartosc','measure',((before+' ') if before else '',unit,(' '+after) if after else '')))
 require(bool(cs))
 q='Porównaj źródła '+a+' i '+b+' pod kątem '+topic
 goal=HostGoal(state.chat.project_key(),q,topic,tuple(cs),(a,b),True)
 authorize_goal(goal,Binding(1,goal.scope,0,digest(goal_record(goal))))
 return goal
@dataclass
class Review:
 token:str
 goal:HostGoal
 epoch:int
 request_sha:str
 expires:int

class Host:
 def __init__(self,state,key):
  self.state=state;self.chat=state.chat;self.key=key;self.auth=Auth(key,DOMAIN);self.review=None;self.p=None
 def now(self):import time;return int(time.time()*1000)
 def active(self,b):
  try:
   raw=setting(self.state,SCOPE);s=self.auth.open(raw)
   return s['turn']==b.turn and s['scope']==b.scope and s['generation']==b.generation and s['goal_sha']==b.goal_sha and flag(self.state)=='enabled'
  except Exception:return False
 def pilot(self):
  if self.p is None:self.p=PublicReadPilot(self.state,self.key,enabled=True,active=self.active)
  return self.p
 def load(self):
  raw=setting(self.state,SCOPE);s=self.auth.open(raw)
  require(set(s)=={'turn','scope','generation','goal_sha','record'} and s['scope']==self.chat.project_key())
  row=self.chat.db.execute('SELECT id,role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
  require(row is not None and row[0]==s['turn'] and row[1]=='user' and row[3]==0)
  r=s['record'];q=row[2]
  parsed=direct_compare055.requested(q);require(parsed and tuple(parsed[:2])==tuple(r['urls']))
  cs=tuple(Criterion(x['id'],x['kind'],tuple(x['text'])) for x in r['criteria']);g=HostGoal(s['scope'],q,parsed[2],cs,tuple(r['urls']),True)
  b=Binding(s['turn'],s['scope'],s['generation'],s['goal_sha'])
  require(goal_record(g)==r and authorize_goal(g,b)==r)
  return g,b
 def revoke(self,close_pending=False):
  # Called only by trusted owner worker. Legacy user turn stays usable,
  # never restore unsigned scopes. Close a recognized canceled public turn.
  self.review=None
  if self.p is not None:self.p.before_legacy_turn()
  try:
   g,b=self.load()
   if close_pending:self.chat.add('assistant','Plan publiczny zakończono bez zapisu cytatów.')
  except Exception:pass
  with self.chat.db:self.chat.db.execute('DELETE FROM chat_options WHERE name IN (?,?)',(SCOPE,ACTIVE))
  self.p=None
 def prepare(self,data):
  goal=typed(self.state,data);self.review=Review(secrets.token_urlsafe(24),goal,self.chat.pilot_owner_epoch070,digest(goal_record(goal)),self.now()+120000)
  return {'status':'review','token':self.review.token,'preview':goal.question+'\nWarunki: '+', '.join(c.id+': '+(''.join(c.text) if c.kind=='measure' else c.text[0]) for c in goal.criteria),'urls':list(goal.urls),'network_started':False}
 def start(self,token,progress,cancelled):
  v=self.review;require(v is not None and type(token)is str and hmac.compare_digest(token,v.token) and v.epoch==self.chat.pilot_owner_epoch070 and v.goal.scope==self.chat.project_key() and v.request_sha==digest(goal_record(v.goal)) and self.now()<=v.expires)
  import program_pilot_gui070
  program_pilot_gui070.revoke(self.chat,True)
  self.review=None
  self.revoke(close_pending=True)
  local=getattr(self.chat,'_read_pilot070',None)
  if local is not None:local.before_legacy_turn()
  else:
   with self.chat.db:self.chat.db.execute("DELETE FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'")
  g=v.goal
  with self.chat.db:
   turn=self.chat.add('user',g.question,commit=False)
   b=Binding(turn,g.scope,secrets.randbits(52),digest(goal_record(g)))
   self.chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(SCOPE,self.auth.seal({'turn':turn,'scope':b.scope,'generation':b.generation,'goal_sha':b.goal_sha,'record':goal_record(g)})))
  p=self.pilot();x=p.prepare(g,b,explicit_event=True)
  return p.select(g,b,x['token'],explicit_network=True,progress=progress,cancelled=cancelled)
 def recover(self):
  g,b=self.load();return self.pilot().recover(g,b,explicit_event=True)
 def prepare_retry(self):
  g,b=self.load();x=self.pilot().prepare(g,b,explicit_event=True,retry=True)
  return {**x,'preview':'Odczytaj ponownie tylko: '+', '.join(x['urls'])}
 def retry(self,token,progress,cancelled):
  g,b=self.load();return self.pilot().select(g,b,token,explicit_network=True,progress=progress,cancelled=cancelled)
 def checked_display(self,proof):
  require(type(proof)is dict and set(proof)=={"goal_sha","session","receipt_id"})
  g,b=self.load();r=self.pilot().recover(g,b,explicit_event=True)
  require(self.active(b) and all(type(proof[k]) is str and hmac.compare_digest(proof[k],r["anchor"][k]) for k in proof))
  return r
 def publish(self,proof):
  # Explicit display save only, no public GET. Future retry requires new goal.
  r=self.checked_display(proof)
  result=self.chat.result(r['answer'],anchor=r['anchor'])
  self.revoke();return result
 def discard(self,data):
  require(data.get("confirmation") is True)
  if set(data)=={"token","confirmation"}:
   t=data["token"];require(type(t)is str)
   if self.review is not None and hmac.compare_digest(t,self.review.token):self.review=None;return {"status":"review_discarded"}
   if self.p is not None and self.p.pending is not None and hmac.compare_digest(t,self.p.pending[0]):self.p.pending=None;return {"status":"review_discarded"}
   raise ValueError("Nie potwierdziłem tego przeglądu.")
  self.checked_display({k:v for k,v in data.items() if k!="confirmation"});self.revoke(True);return {"status":"discarded"}

def get(state,explicit=False):
 require(flag(state)=='enabled' or explicit)
 x=getattr(state.chat,'_public_ui070',None)
 if x is None:x=Host(state,key_for(state,explicit));state.chat._public_ui070=x
 return x
def before_legacy_turn(state,close_pending=False):
 h=getattr(state.chat,'_public_ui070',None)
 if h is not None:h.revoke(close_pending)
 elif retained(state):
  try:get(state).revoke(close_pending)
  except Exception:
   with state.chat.db:state.chat.db.execute('DELETE FROM chat_options WHERE name IN (?,?)',(SCOPE,ACTIVE))
def action(state,name,data):
 if name=='pilot070_public_status':return {'enabled':flag(state)=='enabled','retained':retained(state)}
 if name=='pilot070_public_enable':
  require(data=={'confirmation':True});get(state,True)
  with state.chat.db:state.chat.db.execute('INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)',(FLAG,'enabled'))
  return {'enabled':True}
 if name=='pilot070_public_disable':
  require(data=={'confirmation':True});before_legacy_turn(state,True)
  if hasattr(state.chat,'_public_ui070'):del state.chat._public_ui070
  with state.chat.db:state.chat.db.execute('INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)',(FLAG,'disabled'))
  return {'enabled':False}
 h=get(state)
 if name=='pilot070_public_prepare':return h.prepare(data)
 if name=='pilot070_public_recover':require(data=={'confirmation':True});return h.recover()
 if name=='pilot070_public_retry_prepare':require(data=={'confirmation':True});return h.prepare_retry()
 if name=='pilot070_public_publish':require(data.get('confirmation') is True);return h.publish({k:v for k,v in data.items() if k!='confirmation'})
 if name=='pilot070_public_discard':return h.discard(data) 
 raise ValueError('Nieznany krok publicznego odczytu.')
def execute(state,data,progress,cancelled):
 require(set(data)=={'op','token','confirmation'} and data['confirmation'] is True)
 h=get(state)
 if data['op']=='start':r=h.start(data['token'],progress,cancelled)
 elif data['op']=='retry':r=h.retry(data['token'],progress,cancelled)
 else:raise ValueError('Nieznany krok publicznego odczytu.')
 return {**r,'history':state.chat.history()}
 raise ValueError('Nieznany krok publicznego odczytu.')
