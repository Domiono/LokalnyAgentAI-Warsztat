"""Authenticated local UI bridge: no model tool, default off. Native key owner separate."""
import goal_acceptance069 as criteria
from read_pilot070 import ReadPilot,Hold,sha,ACTIVE
FLAG='local_goal_pilot_opt_in070'
def flag(state):
 row=state.chat.db.execute('SELECT value FROM chat_options WHERE name=?',(FLAG,)).fetchone()
 return row[0] if row else None
def retained(state):
 return state.chat.db.execute("SELECT 1 FROM chat_options WHERE name=? OR name GLOB 'local_goal_pilot070_*' LIMIT 1",(ACTIVE,)).fetchone() is not None
def provision(state,explicit=False):
 # This is a private process-owned dependency injection seam for the synthetic
 # app fixture only; no HTTP field can provide a key or bypass native storage.
 factory=getattr(state,'_pilot070_host_key_provider',None)
 if factory is not None:return factory(explicit,retained(state))
 from private_experience070 import ReadPilotKeys
 store=ReadPilotKeys(enabled=True)
 try:return store.key(explicit_opt_in=explicit and flag(state) is None,retained_scope=retained(state))
 finally:store.close()
def pilot(state,explicit=False):
 if flag(state)!='enabled' and not explicit:raise Hold('Plan lokalny wyłączony.')
 p=getattr(state.chat,'_read_pilot070',None)
 if p is None:p=ReadPilot(state,provision(state,explicit),enabled=True)
 return p
def typed(state,read,rule):
 if not isinstance(read,str) or not isinstance(rule,str):raise Hold('Podaj cel i konkretne warunki.')
 rows=criteria.parse(rule)
 if not rows:raise Hold('Podaj jawne warunki dla nazwanych plików.')
 obs=[];checks=[];selected=[]
 for i,(path,tool,metric,op,values,_) in enumerate(rows):
  sid='o'+str(i+1);obs.append({'id':sid,'path':path,'tool':tool,'metric':metric});checks.append({'lhs':sid,'relation':op,'rhs':{'literal':list(values)}})
  if path not in selected:selected.append(path)
 return {'goal_sha':sha(read+'\n'+rule),'project':state.chat.project_key(),'outcome':'compare','observations':obs,'criteria':checks},selected
def action(state,name,data):
 if name=='pilot070_read_status':
  return {'enabled':flag(state)=='enabled','retained':retained(state)}
 if name=='pilot070_read_enable':
  if data!={'confirmation':True}:raise Hold('Zatwierdź włączenie testu.')
  p=pilot(state,True)
  with state.chat.db:state.chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(FLAG,'enabled'))
  return {'enabled':True}
 if name=='pilot070_read_disable':
  if data!={'confirmation':True}:raise Hold('Potwierdź wyłączenie.')
  p=getattr(state.chat,'_read_pilot070',None)
  if p is not None:p.before_legacy_turn();del state.chat._read_pilot070
  with state.chat.db:
   state.chat.db.execute("DELETE FROM chat_options WHERE name=? OR name GLOB 'local_goal_pilot070_*'",(ACTIVE,))
   state.chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(FLAG,'disabled'))
  return {'enabled':False}
 if name=='pilot074_health_prepare':
  if set(data)!={'goal'} or not isinstance(data['goal'],str):raise Hold('Podaj dokładny lokalny cel.')
  result=pilot(state).prepare_health(data['goal'],explicit_event=True)
  preview=['Odczyt: '+x['args']['path'] for x in result['plan']['contract']['steps']]
  return {'status':result['status'],'token':result['token'],'preview':'\n'.join(preview),'history':state.chat.history(),'source_read':False}
 if name=='pilot074_health_review':
  if set(data)!={'action','step_id','receipt_sha'} or data['action'] not in ('retry','accept_partial','discard') or not isinstance(data['receipt_sha'],str):raise Hold('Nieprawidłowy wybór.')
  p=pilot(state);current=p.status(explicit_event=True)
  if current.get('status')!='pending_partial' or current.get('receipt_sha')!=data['receipt_sha']:raise Hold('Podgląd nie jest aktualny. Sprawdź plan ponownie.')
  return p.prepare_health_operation(data['action'],data['step_id'],explicit_event=True)
 if name in ('pilot070_read_prepare','pilot070_read_prepare_current'):
  if name.endswith('_current'):
   if set(data)!={'criteria_body'}:raise Hold('Podaj tylko aktualne warunki.')
   result=pilot(state).prepare_current(data['criteria_body'],explicit_event=True)
   spec=result['outcome'];selected=list(dict.fromkeys(o['path'] for o in spec['observations']))
  else:
   if set(data)!={'read_goal','criteria_goal'}:raise Hold('Podaj tylko cel i warunki.')
   p=pilot(state);read=data['read_goal'];rule=data['criteria_goal'];spec,selected=typed(state,read,rule)
   result=p.prepare(read,rule,spec,selected,spec,explicit_event=True)
  preview=['Odczyt: '+path for path in selected]
  byid={o['id']:o for o in spec['observations']}
  for r in spec['criteria']:
   ob=byid[r['lhs']];preview.append(f"Warunek: {ob['path']} — {ob['metric']} {r['relation']} "+' × '.join(map(str,r['rhs']['literal'])))
  # No typed plan or backend authority secret sent as model data; opaque
  # authenticated preview token echoes exact scope, same local owner.
  return {'status':result['status'],'token':result['token'],'preview':'\n'.join(preview),'history':state.chat.history(),'source_read':False}
 if name=='pilot077_review_recover':
  if data!={'confirmation':True}:raise Hold('Potwierdź pokazanie odzyskanego planu.')
  p=pilot(state);result=p.recover_review(explicit_event=True)
  _,row=p.load();last=p.latest()
  if not last or last[0]!=row['turn'] or last[1]!='user':raise Hold('Nieaktualny plan.')
  body=last[2];mode=row.get('binding_mode');spec=result['outcome'];byid={o['id']:o for o in spec.get('observations',[])}
  preview=['Odczyt: '+path for path in row['selected']]
  for r in spec.get('criteria',[]):
   ob=byid[r['lhs']];preview.append(f"Warunek: {ob['path']} — {ob['metric']} {r['relation']} "+' × '.join(map(str,r['rhs']['literal'])))
  if mode=='exact_health074':read,criteria=body,''
  elif mode=='fresh_criteria071':read,criteria='',body
  else:read,criteria=body[:row['read_length']],body[row['read_length']+1:]
  return {'status':result['status'],'token':result['token'],'preview':'\n'.join(preview),'read_goal':read,'criteria_goal':criteria,'mode':mode,'source_read':False,'history':state.chat.history()}
 if name=='pilot070_read_discard':
  if data!={'confirmation':True}:raise Hold('Potwierdź odrzucenie.')
  p=pilot(state);p.before_legacy_turn();return {'status':'discarded'}
 if name=='pilot070_read_progress':
  if data!={}:raise Hold('Nieprawidłowy status.')
  return pilot(state).status(explicit_event=True)
 raise Hold('Nieznany krok planu.')
def execute(state,data,progress,cancelled):
 p=pilot(state)
 if data.get('op')=='select' and set(data)=={'op','token','confirmation'} and data['confirmation'] is True:
  return p.select(data['token'],explicit_selection=True,progress=progress,cancelled=cancelled)
 if data.get('op')=='health_operation' and set(data)=={'op','token','confirmation'} and data['confirmation'] is True:return p.select_health_operation(data['token'],explicit_selection=True,progress=progress,cancelled=cancelled)
 if data=={'op':'resume','confirmation':True}:return p.resume(explicit_resume=True,progress=progress,cancelled=cancelled)
 raise Hold('Wybierz dokładny plan albo świadomie wznów zapisany odczyt.')
