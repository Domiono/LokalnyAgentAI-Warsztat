"""Research HOLD: typed outcome completeness preflight, not a natural-language parser.
The trusted host must independently bind desired outcome and slots from user request/selection.
A model cannot select trusted outcome, scope or authorize. Reuses canonical plan/report contracts.
"""
import re,sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]/'recovery069/exact-source/bob-python';sys.path.insert(0,str(BASE))
import goal_contract068 as c,goal_acceptance069 as criteria
from goal_flow068 import lexical_path
from natural_chat import fold
METRICS={(tool,label):(pattern,2 if tool=='png' else 1) for tool,label,_,pattern in criteria.METRICS}
OPS={'=','<','>','<=','>='}
def copy(x):return json.loads(c.canonical(x))
def valid_id(x):return isinstance(x,str) and c.ID.fullmatch(x) is not None
def valid_digest(x):return isinstance(x,str) and c.HEX.fullmatch(x) is not None
def values_ok(v,arity):
 return isinstance(v,list) and len(v)==arity and all(type(x) is int and 0<=x<=99999999 for x in v)
def validate(spec,selected):
 """Return list of unresolved/invalid required slots. Nothing executes on incomplete input."""
 try:
  if not isinstance(spec,dict) or set(spec)!={'goal_sha','project','outcome','observations','criteria'}:return ['shape']
  if not valid_digest(spec['goal_sha']) or not valid_digest(spec['project']):return ['identity']
  if spec['outcome'] not in ('observe','compare'):return ['outcome']
  if not isinstance(selected,(list,tuple)) or not 1<=len(selected)<=8 or len(set(selected))!=len(selected) or not all(lexical_path(p) for p in selected):return ['scope']
  obs=spec['observations'];rules=spec['criteria']
  if not isinstance(obs,list) or not 1<=len(obs)<=6 or not isinstance(rules,list) or len(rules)>6:return ['observations']
  rows={};seen=set()
  for o in obs:
   if not isinstance(o,dict) or set(o)!={'id','path','tool','metric'} or not valid_id(o['id']) or o['id'] in rows:return ['observation.id']
   if o['path'] not in selected or not lexical_path(o['path']):return ['observation.path']
   if (o['tool'],o['metric']) not in METRICS:return ['observation.metric']
   if Path(o['path']).suffix.lower()!={'png':'.png','wav':'.wav','csvstructure':'.csv','json':'.json'}[o['tool']]:return ['observation.format']
   ident=(o['path'],o['tool'],o['metric'])
   if ident in seen:return ['duplicate.observation']
   seen.add(ident);rows[o['id']]=o
  if set(selected)!=set(o['path'] for o in obs):return ['scope']
  if spec['outcome']=='observe':return [] if not rules else ['unexpected.criteria']
  if not rules:return ['criteria']
  used=set();seen_rules=set()
  for r in rules:
   if not isinstance(r,dict) or set(r)!={'lhs','relation','rhs'} or r['lhs'] not in rows:return ['criterion.lhs']
   if r['relation'] not in OPS:return ['criterion.relation']
   key=c.digest(r)
   if key in seen_rules:return ['duplicate.criterion']
   seen_rules.add(key)
   l=rows[r['lhs']];arity=METRICS[(l['tool'],l['metric'])][1];rhs=r['rhs'];used.add(r['lhs'])
   if not isinstance(rhs,dict) or set(rhs) not in ({'literal'},{'observation'}):return ['criterion.rhs']
   if 'literal' in rhs:
    v=rhs['literal']
    if not values_ok(v,arity) or l['tool']=='png' and not all(v):return ['criterion.literal']
   else:
    rid=rhs['observation']
    if rid not in rows or rid==r['lhs']:return ['criterion.rhs.observation']
    right=rows[rid]
    if (l['tool'],l['metric'])!=(right['tool'],right['metric']):return ['criterion.metric.compatibility']
    used.add(rid)
  if used!=set(rows):return ['unbound.observations']
  return []
 except (TypeError,KeyError,ValueError,RecursionError):return ['shape']
def prepare(trusted_spec,selected,proposal,scope_authorized):
 """Proposal must equal independent host intent. If no host outcome, clarify, not guess."""
 if proposal!=trusted_spec:return {'status':'needs_input','missing':['goal.agreement']}
 missing=validate(trusted_spec,selected)
 if missing:return {'status':'needs_input','missing':missing}
 if not callable(scope_authorized) or scope_authorized(trusted_spec['project'],tuple(selected)) is not True:return {'status':'needs_input','missing':['scope.current']}
 spec=copy(trusted_spec);steps=[];mapping={};dedup={}
 for o in spec['observations']:
  key=(o['tool'],o['path'])
  if key not in dedup:
   sid=f's{len(steps)+1}';dedup[key]=sid;steps.append({'id':sid,'tool':o['tool'],'args':{'path':o['path']},'effect':'local_read'})
  mapping[o['id']]=dedup[key]
 plan=c.build(spec['goal_sha'],spec['project'],steps,network='none')
 binding={'spec':spec,'selected':list(selected),'plan':plan,'observation_steps':mapping}
 return {'status':'ready','binding':binding,'binding_sha':c.digest(binding)}
def check_binding(prepared,trusted_spec,selected,scope_authorized):
 """Never accept a model-created hash/digest as authority."""
 return prepare(trusted_spec,selected,trusted_spec,scope_authorized)==prepared and prepared.get('status')=='ready'
def read_values(tool,metric,path,report):
 pattern,arity=METRICS[(tool,metric)]
 s=fold(report)
 if tool=='json' and s.startswith(fold(path)+': '):s=s[len(fold(path))+2:]
 match=re.search(pattern,s)
 if not match:return None
 vals=[int(x) for x in match.groups()]
 return vals if values_ok(vals,arity) else None
def finalize(prepared,trusted_spec,selected,verified_results,verify_receipt,scope_authorized):
 """Trusted adapter's independent verifier required; no arbitrary prose/partial receipt.
Complete compare only after ALL required typed observations and ALL predicates evaluated.
"""
 if not check_binding(prepared,trusted_spec,selected,scope_authorized):return {'status':'inconclusive','reason':'goal.binding'}
 b=prepared['binding'];plan=b['plan'];steps=plan['steps']
 if not isinstance(verified_results,dict) or set(verified_results)!={s['id'] for s in steps}:return {'status':'inconclusive','reason':'missing.observation'}
 by_id={s['id']:s for s in steps};values={}
 for o in b['spec']['observations']:
  sid=b['observation_steps'][o['id']];r=verified_results[sid];s=by_id[sid]
  if not c.valid_result(s,r) or r['status']!='verified' or verify_receipt(s,r) is not True:return {'status':'inconclusive','reason':'unverified.observation'}
  v=read_values(o['tool'],o['metric'],o['path'],r['message'])
  if v is None:return {'status':'inconclusive','reason':'missing.metric'}
  values[o['id']]=v
 if b['spec']['outcome']=='observe':return {'status':'verified','outcome':'observe','values':values}
 out=[]
 for r in b['spec']['criteria']:
  lhs=values[r['lhs']];rhs=r['rhs'].get('literal')
  if rhs is None:rhs=values[r['rhs']['observation']]
  if len(lhs)!=len(rhs):return {'status':'inconclusive','reason':'criterion.arity'}
  op=r['relation']
  ok=all((x==y if op=='=' else x<y if op=='<' else x>y if op=='>' else x<=y if op=='<=' else x>=y) for x,y in zip(lhs,rhs))
  out.append({'lhs':r['lhs'],'relation':op,'actual':lhs,'target':rhs,'met':ok})
 return {'status':'verified','outcome':'compare','criteria':out,'all_met':all(r['met'] for r in out)}
