"""Bounded JSON Schema and independent strict validator. No authorization."""
import re
def obj(props):return {'type':'object','properties':props,'required':list(props),'additionalProperties':False}
def enum(*x):return {'enum':list(x)}
def const(x):return {'const':x}
metrics={'szyld.png':['png_dimensions'],'ikonka.png':['png_dimensions'],'lektor.wav':['wav_channels','wav_rate'],'zapasy.csv':['csv_columns','csv_rows'],'manifest.json':['json_duplicate_keys'],'poradnik.txt':['text']}
def integer(lo=0,hi=99999999):return {'type':'integer','minimum':lo,'maximum':hi}
def number():return {'type':'number','exclusiveMinimum':0,'maximum':10000}
def array_of_int(n,lo=0):return {'type':'array','items':integer(lo),'minItems':n,'maxItems':n}
def step(tool,args):return obj({'tool':const(tool),'args':obj(args)})
steps=[]
for path,ms in metrics.items():
 for m in ms:
  steps.append(step('read',dict(path=const(path),metric=const(m))))
  if m=='text':continue
  t=[array_of_int(2 if m=='png_dimensions' else 1,1 if m=='png_dimensions' else 0)]
  if m=='png_dimensions':t.append(const('ikonka.png' if path=='szyld.png' else 'szyld.png'))
  steps.append(step('compare',dict(path=const(path),metric=const(m),relation=enum('=','<','>','<=','>='),target={'anyOf':t})))
steps.extend([step('diagnose',dict(path=const('koszyk.py'))),step('propose_fix',dict(path=const('koszyk.py'),goal={'type':'string','minLength':1,'maxLength':180})),step('test_candidate',dict(path=const('koszyk.py'),test_path=const('test_koszyk.py'))),
 step('geometry',dict(kind=const('box'),width=number(),depth=number(),height=number(),unit=enum('cm','m'))),
 step('create_copy',dict(source=enum('szyld.png','ikonka.png'),destination={'type':'string','pattern':r'^[A-Za-z0-9_-]{1,48}\.png$'},width=integer(1,8192),height=integer(1,8192))),
 step('public_read',dict(url={'type':'string','pattern':r'^https://[^\s]{1,200}$'}))])
SCHEMA={'anyOf':[obj({'decision':const('plan'),'steps':{'type':'array','items':{'anyOf':steps},'minItems':1,'maxItems':6},'missing':const('')}),
 obj({'decision':const('clarify'),'steps':{'type':'array','maxItems':0,'items':{'type':'object'}},'missing':enum('path','target','criterion','source','destination','selection')}),
 obj({'decision':enum('hold','chat'),'steps':{'type':'array','maxItems':0,'items':{'type':'object'}},'missing':const('')})]}
def check(schema,x):
 # Independent deterministic small subset of JSON Schema used above. Never executes.
 if 'anyOf' in schema:return any(check(s,x) for s in schema['anyOf'])
 if 'const' in schema:return type(x)==type(schema['const']) and x==schema['const']
 if 'enum' in schema:return any(type(x)==type(v) and x==v for v in schema['enum'])
 t=schema.get('type')
 if t=='object':return isinstance(x,dict) and set(x)==set(schema.get('required',[])) and all(check(s,x[k]) for k,s in schema.get('properties',{}).items())
 if t=='array':return isinstance(x,list) and schema.get('minItems',0)<=len(x)<=schema['maxItems'] and all(check(schema['items'],v) for v in x)
 if t=='integer':return type(x) is int and schema['minimum']<=x<=schema['maximum']
 if t=='number':return type(x) in (int,float) and schema['exclusiveMinimum']<x<=schema['maximum']
 if t=='string':return isinstance(x,str) and schema.get('minLength',0)<=len(x)<=schema.get('maxLength',4096) and ('pattern' not in schema or re.fullmatch(schema['pattern'],x) is not None)
 return False
def valid(x):
 if not check(SCHEMA,x):return False
 # Additional cross-field checks remain separate. This still does not establish user's actual intent.
 steps=x['steps'];candidate=False
 for s in steps:
  t,a=s['tool'],s['args']
  if t=='create_copy' and a['destination'] in metrics:return False
  if t=='propose_fix':candidate=True
  if t=='test_candidate' and not candidate:return False
 return True
