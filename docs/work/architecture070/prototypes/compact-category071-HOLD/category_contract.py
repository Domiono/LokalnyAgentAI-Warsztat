"""Pure classifier output validator; no dispatch or authority."""
import json,re
LABELS=('T','R','W','P','A','G','M','U');ACTION=frozenset('RWPAGM')
SCHEMA={'type':'object','properties':{'category':{'enum':list(LABELS)}},'required':['category'],'additionalProperties':False}
def parse(raw,complete=True,unexpected=False):
 def pairs(xs):
  d={}
  for k,v in xs:
   if k in d:raise ValueError('duplicate')
   d[k]=v
  return d
 def invalid(x):raise ValueError('nonfinite')
 if type(raw) is not str or complete is not True or unexpected is not False:return None
 try:
  if len(raw.encode('utf8'))>512:return None
  x=json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
 except (ValueError,TypeError,UnicodeError,RecursionError):return None
 return x['category'] if type(x) is dict and set(x)=={'category'} and type(x['category']) is str and x['category'] in LABELS else None
def apparent_action(raw,unexpected=False):
 # Preserve any apparent action-like category from malformed/uncomplete output.
 if unexpected:return True
 if type(raw) is not str:return False
 observed=[]
 def pairs(xs):
  observed.extend(v for k,v in xs if k=='category' and type(v) is str)
  return dict(xs)
 try:
  if len(raw.encode('utf8'))<=512:json.loads(raw,object_pairs_hook=pairs)
 except (ValueError,TypeError,UnicodeError,RecursionError):pass
 return bool(any(v in ACTION for v in observed) or re.search(r'"category"\s*:\s*"[RWPAGM]"',raw))
def advisory(raw,complete=True,unexpected=False):
 category=parse(raw,complete,unexpected)
 return {'category':category or 'U','valid':category is not None,'authority':False,'dispatch':False,'fields_verified':False,'requires_explicit_host_selection':True}
