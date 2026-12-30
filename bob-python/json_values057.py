"""Read-only bounded comparison of decoded JSON scalar values, including ordered arrays."""
import json,re
from decimal import Decimal
from json_format052 import validate
from program_adapters import safe_path
from project_read import scrub
class Number(str):pass
def request(text):
 m=re.fullmatch(r'(?iu)(?:porównaj|porownaj)\s+(?:wartości|wartosci)\s+json\s+([A-Za-z0-9_./-]{1,160}\.json)\s+(?:i|oraz)\s+([A-Za-z0-9_./-]{1,160}\.json)[?!]?',text.strip())
 return m.groups() if m else None
def records(source):
 validate(source);v=json.loads(source,parse_int=Number,parse_float=Number);out={}
 def visit(v,p,d):
  if d>64 or len(out)>=1000 or len(p)>1024:raise ValueError('limit')
  if isinstance(v,Number):
   if len(v)>128:raise ValueError('number')
   n=Decimal(v)
   if abs(n.as_tuple().exponent)>10000:raise ValueError('number')
   out[p]=('number',n)
  elif type(v)==dict:
   out[p]=('object',None)
   for k,x in v.items():visit(x,p+'/'+k.replace('~','~0').replace('/','~1'),d+1)
  elif type(v)==list:
   out[p]=('array',None)
   for i,x in enumerate(v):visit(x,p+'/'+str(i),d+1)
  elif v is None:out[p]=('null',None)
  elif type(v)==bool:out[p]=('boolean',v)
  else:out[p]=('string',v)
 visit(v,'',0);return out
def safe_label(p):
 if not p:return '(korzeń)'
 if not re.fullmatch(r'(?:/[A-Za-z0-9_.~-]{1,32}){1,8}',p) or re.search(r'(?i)secret|token|password|haslo|credential|private|api[_-]?key|pesel|pin|karta',p) or scrub(p)!=p:return None
 return p
def report(a,b):
 x,y=records(a),records(b);common=x.keys()&y.keys()
 types=sorted(p for p in common if x[p][0]!=y[p][0])
 changes=sorted(p for p in common if x[p][0]==y[p][0] and x[p][0] not in ('object','array') and x[p][1]!=y[p][1])
 result=f'Wartości JSON: zmienione wartości skalarne {len(changes)}, zmienione typy {len(types)}, ścieżki tylko w pierwszym {len(x.keys()-y.keys())}, tylko w drugim {len(y.keys()-x.keys())}.'
 visible=[q for p in changes if (q:=safe_label(p))]
 for p in visible[:8]:result+='\n• zmiana: '+p
 if len(visible)!=len(changes) or len(visible)>8:result+='\nNie pokazuję pozostałych lub chronionych ścieżek.'
 return result+'\nPorównuję zdekodowane teksty, liczby dziesiętne dokładnie, tablice według indeksu od zera; kolejność kluczy obiektów bez znaczenia. Nie ujawniam wartości i nie zmieniam plików.'
def run(w,req):
 paths=[safe_path(w.root,p,{'.json'}) for p in req]
 if paths[0]==paths[1]:raise ValueError('two files')
 texts=[]
 for p in paths:
  with p.open('rb') as f:raw=f.read(80001)
  if len(raw)>80000:raise ValueError('limit')
  texts.append(raw.decode('utf-8','strict'))
 return report(*texts)
