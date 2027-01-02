"""Isolated opt-in private spatial revision host. No model or arbitrary filesystem path from HTTP."""
import base64,copy,hmac,json,sqlite3
from pathlib import Path
from geometry_desktop_review070 import need,sha,Hold
from private_experience070 import ProtectedStore,Dpapi,_private_root,_open
from saved_revision076 import Store,edit,canon
from spatial_assembly075 import strict_plan,prepare
PURPOSE=b'BobAI/spatial-revision076/protected-key/1\0'
ACTIONS=tuple('pilot070_geometry_saved_'+n for n in ('status','enable','adopt','current','prepare','run','keep','discard','undo','export'))

def install_qa_vault(state,root,vault):
 # Local test harness only; never accessible via State.action or API fields.
 state._saved_spatial076_qa=(Path(root),vault)

def get(state):return getattr(state,'_saved_spatial076',None)
def available(state):return getattr(state,'_saved_spatial076_qa',None) is not None or Dpapi().available

def activate(state,rt):
 need(get(state) is None and available(state));qa=getattr(state,'_saved_spatial076_qa',None);root,vault=qa if qa is not None else (_private_root(),Dpapi());root=Path(root)
 p=ProtectedStore();p.purpose=PURPOSE;p.vault=vault;p.db=_open(root,'spatial-revision076.sqlite')
 try:
  # Refuse new key if retained version/head evidence exists, even if key state
  # was removed/altered. Never reuse read-pilot or experience key/database.
  tables={r[0] for r in p.db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
  retained=any(t in tables and p.db.execute('SELECT 1 FROM '+t+' LIMIT 1').fetchone() for t in ('versions','heads'))
  if p.status()!='enabled':need(p.status()=='disabled' and not retained and p.opt_in(explicit=True,retained_scope=False))
  state._saved_spatial076=Store(p,rt,enabled=True)
 except BaseException:p.close();raise

def cancel(state):
 q=get(state)
 if q is not None:q.cancel()

def retire_stale(state):
 import geometry_gui070 as g
 q=get(state)
 if q is not None and q.pending is not None and q.pending.scope!=g.scope(state):q.cancel()
def close(state):
 q=get(state)
 if q is not None:q.close();state._saved_spatial076=None

def scope(state):
 import geometry_gui070 as g
 # Do not reuse a saved manual object when chat has been cleared or changed.
 # This prototype intentionally needs same exact conversation state on reopen.
 need(state.chat.db.execute('SELECT 1 FROM chat_messages LIMIT 1').fetchone() is not None)
 return g.scope(state)

def diff_spec(old,new):
 need(type(new)==dict and set(new)=={'parts','contacts'} and type(new['parts'])==list and type(new['contacts'])==list)
 before=old['parts'];after=new['parts'];need(len(after)>=len(before) and len(after)<=6 and new['contacts'][:len(old['contacts'])]==old['contacts']);ops=[]
 for a,b in zip(before,after):
  need(type(b)==dict and set(a)==set(b) and a['id']==b['id'] and a['shape']==b['shape'] and type(b['holes'])==list and b['holes'][:len(a['holes'])]==a['holes'])
  for field in ('dimensions','center','pivot','material'):
   if canon(a[field])!=canon(b[field]):ops.append({'op':'set','id':a['id'],'field':field,'before':a[field],'after':b[field]})
  for hole in b['holes'][len(a['holes']):]:ops.append({'op':'append_hole','id':a['id'],'hole':hole})
 added=after[len(before):];contacts=new['contacts'][len(old['contacts']):];need(len(added)==len(contacts))
 for part,contact in zip(added,contacts):ops.append({'op':'append_part','part':part,'contact':contact})
 need(edit(old,ops)==new);return ops

def current(store,s):
 v=store.head(s);need(v is not None);rec,_,raw,_,_=store._read(s,v);store.load(s,v,raw);return v,rec,raw

def view(store,s):
 v,rec,raw=current(store,s);return {'version':v,'sha':sha(raw),'spec':rec['spec'],'can_undo':rec['parent'] is not None,'retained_local':True}

def action(state,name,data,rt,p):
 from geometry_gui070 import idle
 n=name.removeprefix('pilot070_geometry_saved_');q=get(state)
 if n=='status':need(data=={});return {'available':available(state),'enabled':q is not None}
 if n=='enable':need(data=={'confirmation':True});activate(state,rt);return {'enabled':True}
 need(q is not None and q.runtime is rt);s=scope(state)
 if n=='adopt':
  need(set(data)=={'token','sha','confirmation'} and data['confirmation'] is True and p.same(data['token'],p.review) and p.current(s) and p.artifact is not None and data['sha']==p.sha==sha(p.artifact))
  snapshot=p._assembly_current;meta=snapshot.get('spatial') if isinstance(snapshot,dict) else None;need(meta is not None and q.head(s) is None);epoch=p.epoch;source=bytes(p.artifact);receipts={k:v[1] for k,v in snapshot['receipts'].items()};need(p.owned(epoch) and scope(state)==s)
  v,raw=q.adopt(s,meta['goal'],meta['spec'],receipts,source,explicit=True);need(raw==source);p.cancel_owned(epoch);return {**view(q,s),'saved':True,'project_written':False}
 # Other saved operations cannot silently retire an unrelated ordinary pending plan.
 need(p.draft is None and p.review is None and p.ticket is None)
 if n=='current':need(data=={});return view(q,s)
 if n=='prepare':
  need(set(data)=={'version','sha','spec','confirmation'} and data['confirmation'] is True);v,rec,raw=current(q,s);need(v==data['version'] and sha(raw)==data['sha']);ops=diff_spec(rec['spec'],data['spec']);goal='Ręczna zmiana wcześniej zachowanego zestawu części';d=q.offer(s,v,raw,goal,ops,explicit=True);_,_,summary,_=strict_plan(prepare(goal,s,data['spec'],host_confirmed=True),goal,s);return {'token':d.token,'summary':summary,'saved':False}
 if n=='run':
  need(set(data)=={'token','confirmation'} and data['confirmation'] is True and q.pending is not None and hmac.compare_digest(data['token'],q.pending.token) and q.pending.scope==s);d=q.pending;v,proof=q.run(d,explicit=True,confirmed_idle=lambda:idle(state),cancelled=lambda:scope(state)!=s or get(state) is not q);return {'token':v.token,'sha':sha(v.glb),'preview64':base64.b64encode(v.png).decode(),'computed_parts':list(v.computed),'saved':False}
 if n=='keep':
  need(set(data)=={'token','sha','confirmation'} and data['confirmation'] is True and q.preview is not None and q.preview.draft.scope==s and hmac.compare_digest(data['token'],q.preview.token) and data['sha']==sha(q.preview.glb));q.keep(q.preview,explicit=True);return {**view(q,s),'saved':True,'project_written':False}
 if n=='discard':
  need(set(data)=={'token','confirmation'} and data['confirmation'] is True);active=q.preview or q.pending;need(active is not None and hmac.compare_digest(data['token'],active.token) and (active.draft.scope if q.preview else active.scope)==s);q.cancel();return {'saved':False}
 if n in ('undo','export'):
  need(set(data)=={'version','sha','confirmation'} and data['confirmation'] is True and q.pending is None and q.preview is None);v,rec,raw=current(q,s);need(v==data['version'] and sha(raw)==data['sha'])
  if n=='undo':q.undo(s,v,raw,explicit=True);return {**view(q,s),'saved':True,'project_written':False}
  return {'glb64':base64.b64encode(raw).decode(),'sha':sha(raw),'filename':'Bob-model-3D.glb','project_written':False}
 raise Hold('Nieznane działanie')
