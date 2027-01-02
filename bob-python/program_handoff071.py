"""Existing signed generalized program source -> contextual role and explicit action.
No model/phrase aliases/new generator/auto-build. Never trust a visible anchor alone.
"""
import time,secrets,hmac,json
from auth070 import Auth
import goal_contract068 as c,goal_flow068 as goals,program_backend071 as backend
import program_pilot_gui070 as pg,app_intent069 as roles,turn_frame_gui070 as frame
from program_pilot070 import Hold,latest,sha
KIND='program_handoff071'
KEY='program_handoff_current071'
DOMAIN=b'BobAI/program-handoff071/1\0'
KINDS=(backend.numeric.KIND,backend.document.KIND,backend.collection.KIND,backend.computed.KIND,backend.merge.KIND)
BAD='Nie potwierdziłem źródeł programu w tej rozmowie. Niczego nie zbudowałem ani nie zainstalowałem.'
def _auth(p):return Auth(p.key,DOMAIN)
def owners(chat):
 # Stage07 browser review has same-history process-owned previews of its
 # own; a new review must not be superseded by an old program card.
 from browser_review_gui071 import ReviewSession
 b=chat.s.browser066;web=None
 if isinstance(b,ReviewSession):
  pending=b.pending
  web=[b.scope,b.rev,b.epoch,b.project,b.current.get('id') if b.current else None,
       pending.get('token') if pending else None,
       b.held_offer[0] if b.held_offer else None,
       b.held_follow[0] if b.held_follow else None,
       b.held_typed.token if b.held_typed else None]
 return c.digest([frame.owners(chat),web])

def current(chat,anchor):
 """Returns exact signed source pointer only from adjacent source/continuation."""
 if not isinstance(anchor,dict) or anchor.get('kind') not in KINDS+(KIND,):return None
 if pg.flag(chat.s)!='enabled':raise Hold('program feature off')
 p=pg.pilot(chat.s);last=latest(chat)
 if not last or last[1]!='assistant':raise Hold('not current')
 mid=last[0]
 if anchor.get('kind')==KIND:
  row=chat.db.execute('SELECT value FROM chat_options WHERE name=?',(KEY,)).fetchone()
  if not row:raise Hold('no signed pointer')
  m=_auth(p).open(row[0])
  if set(m)!={'mid','project','source_mid','source_sha','answer_sha','user_mid','request_sha'} or m['mid']!=mid or m['project']!=chat.project_key() or m['answer_sha']!=sha(last[2]) or anchor!={'kind':KIND,'source_mid':m['source_mid'],'source_sha':m['source_sha']}:raise Hold('pointer scope')
  u=chat.db.execute('SELECT role,content FROM chat_messages WHERE id=?',(m['user_mid'],)).fetchone()
  if not u or u[0]!='user' or sha(u[1])!=m['request_sha'] or m['user_mid']+1!=mid:raise Hold('pointer request')
  mid=m['source_mid']
 raw=p.saved_source(mid,explicit_event=True);goal=backend.source_goal(raw)
 if not goal:raise Hold('source')
 saved=chat.db.execute('SELECT role,content FROM chat_messages WHERE id=?',(mid,)).fetchone()
 if not saved or saved[0]!='assistant' or saved[1]!=backend.message(goal):raise Hold('source presentation')
 digest=sha(raw)
 if anchor.get('source_sha')!=digest:raise Hold('digest')
 return p,mid,digest,goal,raw
def reply(chat,text,answer,source,actions):
 p,mid,digest,goal,raw=source;auth=_auth(p)
 # Single owner-local commit, no copied archive or assertion of APK.
 anchor={'kind':KIND,'source_mid':mid,'source_sha':digest}
 with chat.db:
  u=chat.add('user',text,commit=False);a=chat.add('assistant',answer,commit=False)
  marker={'mid':a,'project':chat.project_key(),'source_mid':mid,'source_sha':digest,'answer_sha':sha(answer),'user_mid':u,'request_sha':sha(text)}
  chat.db.execute('INSERT INTO chat_anchors VALUES(?,?)',(a,c.canonical(anchor)))
  chat.db.execute('INSERT OR REPLACE INTO chat_options VALUES(?,?)',(KEY,auth.seal(marker)))
  # No stale invisible source pointer when bounded conversation prunes old row.
  if p.saved_source(mid,explicit_event=True)!=raw:raise Hold('source disappeared')
 chat._program_handoff071=None
 out={'answer':answer,'history':chat.history(),'proposals':chat.s.proposals()}
 if actions:
  row={'project':chat.project_key(),'mid':a,'source_mid':mid,'source_sha':digest,'answer_sha':sha(answer),'owners':owners(chat),'incarnation':p.incarnation,'actions':actions,'nonce':secrets.token_hex(16),'until':int(time.time())+120}
  token=auth.seal(row);chat._program_handoff071=(token,row)
  out['program_handoff071']={'token':token,'title':goal['title'],'actions':actions}
 return out
def route(chat,text,anchor):
 if not isinstance(anchor,dict) or anchor.get('kind') not in KINDS+(KIND,):return None
 command=roles.classify(text,verified_program=True)
 if command not in ('build','build_info','status','test','install_info','hold'):
  # Only unresolved ordinary context can fall into a wrong subject / public
  # platform research. No new role classifier or tool chosen here.
  from conversation_failure070 import unresolved_reference
  if command is not None or not unresolved_reference(text):return None
  command='clarify'
 if not goals.valid_text(text):return None # retain existing sensitive guard
 try:source=current(chat,anchor)
 except (ValueError,OSError,TypeError,KeyError):
  chat.add('user',text);return chat.result(BAD)
 if source is None:return None
 p,mid,digest,goal,raw=source
 # Probe availability only, never build from a question or chat text.
 title=goal['title'];ready=backend.toolchain_status(raw);actions=[]
 desc='Potwierdzone źródła ZIP programu „'+title+'”. Nie potwierdziłem gotowego APK.'
 if ready:cap='Lokalny zestaw kompilacji jest dostępny. Mogę spróbować zbudować pakiet testowy po Twoim wyborze.'
 else:cap='Nie potwierdziłem kompletnego lokalnego zestawu SDK/JDK. Mogę przekazać te źródła; bez niego nie powstanie APK.'
 if command in ('build','build_info'):
  answer=desc+' '+cap+' Nie instalowałem aplikacji.'
  actions=['build','download'] if ready else ['download']
 elif command=='status':
  answer=desc+' Możesz pobrać dokładnie te źródła.';actions=['download']
 elif command=='test':
  answer=desc+' Potwierdziłem źródła, nie uruchomienie na telefonie. Nie testowałem instalacji ani działania urządzenia.';actions=['download']
 elif command=='install_info':
  answer=desc+' Instalacja jest osobnym działaniem. Nie instalowałem aplikacji.';actions=['download']
 elif command=='hold':answer=roles.HOLD
 else:answer=desc+' Czy chodzi o pobranie źródeł, lokalne przygotowanie APK czy informację o instalacji?'
 return reply(chat,text,answer,source,actions)
def select(state,data):
 chat=state.chat;entry=getattr(chat,'_program_handoff071',None)
 if set(data)!={'token','action','confirmation'} or data['confirmation'] is not True or not entry or type(data['token']) is not str:raise Hold('no selection')
 token,row=entry
 anchor=chat.last_anchor()
 try:p,mid,digest,goal,raw=current(chat,anchor) or (None,None,None,None,None)
 except (ValueError,OSError,TypeError,KeyError) as exc:raise Hold(BAD) from exc
 if p is None or not hmac.compare_digest(token.encode(),data['token'].encode()) or c.canonical(_auth(p).open(token))!=c.canonical(row) or data['action'] not in row['actions'] or time.time()>row['until']:raise Hold('stale action')
 last=latest(chat)
 if [row['project'],row['mid'],row['source_mid'],row['source_sha'],row['answer_sha'],row['owners'],row['incarnation']]!=[chat.project_key(),last[0],mid,digest,sha(last[2]),owners(chat),p.incarnation]:raise Hold('scope changed')
 chat._program_handoff071=None
 if data['action']=='download':return {'status':'source_ready','archive':raw,'installed':False,'apk_ready':False}
 if data['action']=='build':return p.build_saved(mid,explicit_build=True)
 raise Hold('unknown action')
