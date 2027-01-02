"""Optional explicit host UI; no model tool and no speculative legacy dispatch."""
from read_pilot070 import Hold
import read_pilot_gui070 as read
from turn_frame070 import TurnFrame,KEY
import conversation_failure070 as failure
import goal_flow068 as goals

FLAG='conversation_frame_enabled070_HOLD'
def enabled(state):
 row=state.chat.db.execute('SELECT value FROM chat_options WHERE name=?',(FLAG,)).fetchone()
 return row is not None and row[0]=='enabled' and read.flag(state)=='enabled'
def frame(state):
 if not enabled(state):raise Hold('Doprecyzowanie rozmowy wyłączone.')
 old=getattr(state.chat,'_turn_frame070',None)
 pilot=read.pilot(state)
 if old is None or old.pilot is not pilot:
  # Existing protected key only; no new key provisioning by a frame.
  old=TurnFrame(state,pilot,read.provision(state),enabled=True)
  state.chat._turn_frame070=old
 return old
def invalidate(chat):
 # Ordinary ingress never leaves an old challenge reusable, even if a
 # repeated history row id is reused after clear.
 if hasattr(chat,'_frame_offer_scope070'):del chat._frame_offer_scope070
 if chat.db.execute('SELECT 1 FROM chat_options WHERE name=?',(KEY,)).fetchone():
  with chat.db:chat.db.execute('DELETE FROM chat_options WHERE name=?',(KEY,))
def owners(chat):
 # Same-row peer review can be replaced without appending history (public
 # preview); no old frame click may cancel or consume a newer owner.
 import goal_contract068 as c
 pub=getattr(chat,'_public_ui070',None);p=getattr(pub,'p',None);review=getattr(pub,'review',None)
 program=getattr(chat,'_program_pilot070',None);reader=getattr(chat,'_read_pilot070',None)
 pending=getattr(program,'pending',None)
 rows=list(chat.db.execute("SELECT name,value FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','public_capture_state070_HOLD','local_goal_pilot_active070_HOLD','local_goal_pilot_opt_in070','public_capture_opt_in070','program_pilot_opt_in070') ORDER BY name"))
 geo=getattr(chat.s,'_geometry070_review',None)
 geometry_owner=None if geo is None else [id(geo),geo.epoch,geo.draft,geo.review,geo.ticket]
 return c.digest([geometry_owner,rows,getattr(review,'token',None),getattr(p,'pending',None)[0] if getattr(p,'pending',None) else None,getattr(program,'incarnation',None),pending[0] if pending else None,getattr(reader,'pending',None)])
PENDING_NOTICE='Nie rozstrzygam wcześniejszego planu. Wróć do jego panelu lub podaj nowy cel wprost.'
def pending_turn(chat):
 # Detect current host-owned unresolved turn without activating/reading any
 # adapter. A pending review is not an interrupted model answer.
 row=chat.db.execute('SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
 if row is None or row[1]!='user':return False
 from read_pilot070 import sha
 project=chat.project_key();program=getattr(chat,'_program_pilot070',None);read=getattr(chat,'_read_pilot070',None);pub=getattr(chat,'_public_ui070',None)
 def same(x):return isinstance(x,dict) and x.get('turn')==row[0] and x.get('project')==project and x.get('request_sha')==sha(row[2])
 if getattr(program,'pending',None) and same(program.pending[0]):return True
 if getattr(read,'pending',None) and same(read.pending[1]):return True
 try:
  if read is not None:
   _,active=read.load()
   if same(active) and active.get('phase') in ('approved','review'):return True
  elif chat.db.execute("SELECT 1 FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'").fetchone():return True # retained but not reauthenticated
 except (ValueError,TypeError,KeyError):return True
 if pub is not None:
  try:pub.load();return True
  except (ValueError,TypeError,KeyError):pass
 elif chat.db.execute("SELECT 1 FROM chat_options WHERE name='public_capture_scope070_HOLD'").fetchone():return True
 return False
def review_pending(chat):
 # A same-history peer review may exist after an ordinary assistant answer.
 # Its presence warrants holding ambiguous ingress, not claiming its result.
 public=getattr(chat,'_public_ui070',None)
 return getattr(public,'review',None) is not None or geometry_review_pending(chat)
def geometry_review_pending(chat):
 geo=getattr(chat.s,'_geometry070_review',None)
 if geo is None:return False
 from geometry_gui070 import scope
 return geo.current(scope(chat.s)) and any(x is not None for x in (geo.draft,geo.review,geo.ticket))
def maybe_offer(chat,text):
 if not enabled(chat.s):return None
 a=chat.last_anchor()
 # Existing grammatical ambiguity predicate; no new task-specific aliases.
 # Mount only if previous reply uncompleted or exact signed local receipt role.
 if not (failure.boundary(chat) is not None or isinstance(a,dict) and a.get('kind')=='local_read_pilot070' or review_pending(chat)):return None
 if not failure.unresolved_reference(text) and not (failure.boundary(chat)=='orphan' and goals.explicit_recovery_action(text) is not None):return None
 if not goals.valid_text(text):return None # existing privacy/legacy guard
 if pending_turn(chat):
  invalidate(chat)
  return {'history':chat.history(),'frame_notice':PENDING_NOTICE,'frame_draft':text}
 if not failure.unresolved_reference(text):return None
 try:
  f=frame(chat.s);x=f.offer(text,explicit_event=True)
  chat._frame_offer_scope070=(x['token'],owners(chat))
 except (ValueError,OSError,KeyError,TypeError):
  # Fail safely, never fall through to automatic public/local tools.
  return {'history':chat.history(),'frame_notice':'Nie potwierdziłem zakresu rozmowy. Podaj cel wprost.','frame_draft':text}
 return {'history':chat.history(),'frame':x,'frame_draft':text}
def action(state,name,data):
 if name=='turn070_status':
  if data!={}:raise Hold('Nieprawidłowy status.')
  return {'enabled':enabled(state),'read_enabled':read.flag(state)=='enabled'}
 if name=='turn070_enable':
  if data!={'confirmation':True} or read.flag(state)!='enabled':raise Hold('Najpierw włącz test planu lokalnego.')
  read.pilot(state);key=read.provision(state)
  p=TurnFrame(state,read.pilot(state),key,enabled=True)
  if p.store.load() is not None:p.load()
  with state.chat.db:state.chat.db.execute('INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)',(FLAG,'enabled'))
  state.chat._turn_frame070=p;return {'enabled':True}
 if name=='turn070_disable':
  if data!={'confirmation':True}:raise Hold('Potwierdź wyłączenie.')
  invalidate(state.chat)
  with state.chat.db:state.chat.db.execute('INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)',(FLAG,'disabled'))
  if hasattr(state.chat,'_turn_frame070'):del state.chat._turn_frame070
  return {'enabled':False}
 if name=='turn070_choose':
  if set(data)!={'token','draft','choice','confirmation'} or data['confirmation'] is not True:raise Hold('Wybierz dokładne działanie.')
  if getattr(state.chat,'_frame_offer_scope070',None)!=(data['token'],owners(state.chat)):raise Hold('Zakres rozmowy się zmienił.')
  out=frame(state).choose(data['token'],data['draft'],data['choice'],explicit_choice=True)
  return {'frame_choice':out,'history':state.chat.history()}
 raise Hold('Nieznany krok rozmowy.')
