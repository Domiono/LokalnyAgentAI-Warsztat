"""Local explicit program review, no new model dispatch path."""
import sqlite3
import goal_contract068 as contract
import program_advice070 as advice
from program_pilot070 import ProgramPilot070,Hold,latest,sha
FLAG='program_pilot_opt_in070'
ACTIONS={'pilot070_program_'+s for s in ('status','enable','disable','prepare','manual','select','discard','keep')}
def flag(s):
 r=s.chat.db.execute("SELECT value FROM chat_options WHERE name=?",(FLAG,)).fetchone();return r[0] if r else None
def retained(s):
 return s.chat.db.execute("SELECT 1 FROM chat_options WHERE name GLOB 'flow_program_receipt070_*' LIMIT 1").fetchone() is not None
def provision(s,explicit=False):
 factory=getattr(s,'_program070_host_key_provider',None)
 if factory is not None:return factory(explicit,retained(s))
 from private_experience070 import ProtectedStore,_open,_private_root
 k=ProtectedStore();k.purpose=b'BobAI/program-pilot070/protected-key/1\0';k.db=_open(_private_root(),'program-pilot.sqlite')
 try:
  if k.status()=='enabled':return k.key()
  if explicit and flag(s) is None and not retained(s) and k.opt_in(explicit=True,retained_scope=False):return k.key()
  raise Hold("Nie potwierdziłem prywatnego klucza programu.")
 finally:k.close()
def pilot(s,explicit=False):
 if flag(s)!='enabled' and not explicit:raise Hold("Test programu wyłączony.")
 p=getattr(s.chat,'_program_pilot070',None)
 if p is None:p=ProgramPilot070(s,provision(s,explicit),enabled=True)
 return p
def revoke(chat,close=False):
 p=getattr(chat,'_program_pilot070',None)
 if p is not None:
  pending=p.pending;p.before_legacy_turn()
  if close and pending:
   r=latest(chat)
   if r and r[0]==pending[0]['turn'] and r[1]=='user':
    chat.result("Plan programu został odrzucony. Nie zapisano źródeł i niczego nie uruchomiono.")
def _scope(s,p):
 # Capture exact State ownership at start of advisory, not just project ID.
 # All fields are private in-process; nothing is sent to the model.
 chat=s.chat;public=getattr(chat,'_public_ui070',None);read=getattr(chat,'_read_pilot070',None)
 slot=p.pending
 program_slot=None if slot is None else (id(slot),contract.canonical(slot[0]),contract.digest(slot[1]),slot[2],sha(slot[3]) if slot[3] is not None else None)
 review=getattr(public,'review',None);pp=getattr(public,'p',None);public_slot=getattr(pp,'pending',None)
 read_slot=getattr(read,'pending',None)
 keys=tuple(chat.db.execute("SELECT name,value FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','public_capture_state070_HOLD','local_goal_pilot_active070_HOLD','local_goal_pilot_opt_in070','public_capture_opt_in070') ORDER BY name"))
 last=chat.db.execute('SELECT id,role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
 return (chat.project_key(),chat.browser_epoch068,chat.pilot_owner_epoch070,last,id(getattr(chat,'_program_pilot070',None)),p.incarnation,program_slot,flag(s),
         id(public),id(review),getattr(review,'token',None),getattr(review,'request_sha',None),id(pp),id(public_slot),public_slot[0] if public_slot else None,
         id(read),id(read_slot),contract.canonical(read_slot) if read_slot is not None else None,keys)
def _closure(s,p):
 # Stage prior *owned* visible closure in same transaction as the accepted
 # replacement. No speculative closure for an unauthenticated old record.
 r=latest(s.chat);slot=p.pending
 if r is not None and slot is not None and r[0]==slot[0]['turn'] and r[1]=='user' and sha(r[2])==slot[0]['request_sha']:
  return "Plan programu został odrzucony. Nie zapisano źródeł i niczego nie uruchomiono."
 public=getattr(s.chat,'_public_ui070',None)
 if public is not None:
  try:public.load();return "Plan publiczny zakończono bez zapisu cytatów."
  except (ValueError,TypeError,KeyError):pass
 return None
def status(s):
 rows=[];source_only=[]
 if flag(s)=='enabled':
  try:
   p=pilot(s)
   for (mid,) in s.chat.db.execute("SELECT id FROM chat_messages WHERE role='assistant' ORDER BY id DESC LIMIT 40"):
    try:
     raw=p.saved_source(mid,explicit_event=True);rows.append(mid)
     import collection_report079 as printable
     if printable.source_goal(raw) is not None:source_only.append(mid)
    except ValueError:pass
  except ValueError:pass
 result={'enabled':flag(s)=='enabled','saved':rows}
 if source_only:result['source_only']=source_only
 return result
def action(s,name,d):
 if name=='pilot070_program_status' and d=={}:return status(s)
 if name in ('pilot070_program_enable','pilot070_program_disable') and d=={'confirmation':True}:
  if name.endswith('_enable'):pilot(s,True);value='enabled'
  else:
   revoke(s.chat,True)
   if hasattr(s.chat,'_program_pilot070'):del s.chat._program_pilot070
   value='disabled'
  with s.chat.db:s.chat.db.execute("INSERT OR REPLACE INTO chat_options VALUES(?,?)",(FLAG,value))
  return status(s)
 p=pilot(s)
 if name in ('pilot070_program_prepare','pilot070_program_manual'):
  prepare=name.endswith('_prepare');profile=None
  if prepare and set(d)=={'objective','profile','operations'}:
   import program_advisory071
   profile=d['profile']
   if type(profile) is not str or profile not in program_advisory071.PROFILES:raise Hold("Zakres")
   program_advisory071.selected_operations(profile,d['operations'])
  elif set(d)!=({'objective'} if prepare else {'objective','form'}):raise Hold("Zakres")
  text=advice.objective(d['objective']);before=_scope(s,p);evidence=None
  if profile:
   proposal=program_advisory071.propose(s,profile,text,d['operations'])
   goal,evidence=proposal if proposal is not None else (None,None)
  else:goal=advice.propose(s,text) if prepare else advice.manual(d['form'])
  if _scope(s,p)!=before:raise Hold("Cel programu zmienił się. Nie przyjąłem starej propozycji.")
  if goal is None:
   result={'status':'clarify','message':'Brakuje sprawdzonego planu. Wybierz pola i działania w formularzu.'}
   if profile:result['profile']=profile
   return result
  preview=advice.preview(goal)+(('\n\n'+evidence) if evidence else '');closure=_closure(s,p)
  if _scope(s,p)!=before:raise Hold("Cel programu zmienił się. Nie przyjąłem starej propozycji.")
  # Commit accepted replacement first. Failed validation, SQLite commit or
  # sealing preserves previous program/read/public ownership and history.
  r=p.prepare(text,goal,explicit_event=True,close_previous=closure)
  # Only an accepted newer user row supersedes peers. Their cleanup helpers
  # still own revocation; old scope already fails exact previous-row check.
  warning=False
  try:
   import public_pilot_gui070
   public_pilot_gui070.before_legacy_turn(s,False)
   read=getattr(s.chat,"_read_pilot070",None)
   if read is not None:read.before_legacy_turn()
   elif s.chat.db.execute("SELECT 1 FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'").fetchone():
    with s.chat.db:s.chat.db.execute("DELETE FROM chat_options WHERE name='local_goal_pilot_active070_HOLD'")
  except (ValueError,sqlite3.Error,OSError):
   warning=True
  return {'status':r['status'],'token':r['token'],'graph_sha':r['graph_sha'],'preview':text+'\n'+preview+('\nNie potwierdziłem porządkowania poprzedniego planu; ten plan dotyczy nowej wiadomości.' if warning else ''),'history':s.chat.history()}
 if name=='pilot070_program_select' and set(d)=={'token','graph_sha','confirmation'} and d['confirmation'] is True:
  if not p.pending or p.pending[0]['graph_sha']!=d['graph_sha']:raise Hold("Plan zmienił się.")
  return p.select(d['token'],p.pending[1],explicit_selection=True)
 if name=='pilot070_program_keep' and set(d)=={'token','source_sha','confirmation'} and d['confirmation'] is True:return p.keep(d['token'],d['source_sha'],explicit_keep=True)
 if name=='pilot070_program_discard' and set(d)=={'token','confirmation'} and d['confirmation'] is True:
  if p.pending is None:p.cancel();raise Hold('Brak aktualnego planu.')
  p.owned(d['token'],p.pending[0]['stage']);revoke(s.chat,True);return {'status':'discarded','history':s.chat.history()}
 raise Hold("Nieprawidłowy krok programu.")
def download(s,d):
 if set(d)!={'id'}:raise Hold("Zakres")
 return pilot(s).saved_source(d['id'],explicit_event=True)
def build(s,d):
 if set(d)!={'id','confirmation'} or d['confirmation'] is not True:raise Hold("Potwierdź budowę.")
 return pilot(s).build_saved(d['id'],explicit_build=True)
