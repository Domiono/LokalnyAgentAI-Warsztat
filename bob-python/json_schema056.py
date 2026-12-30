"""Small explicit top-level JSON Schema subset, fail closed for unsupported keywords."""
import json,re
from json_format052 import validate
TYPES={'string','number','boolean','object','array','null'}
ROOT={'type','properties','required','additionalProperties'}
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|zweryfikuj)\s+json\s+([A-Za-z0-9_./-]{1,160}\.json)\s+(?:według|wedlug)\s+schematu\s+([A-Za-z0-9_./-]{1,160}\.json)[?!]?',text.strip())
 return m.groups() if m else None
def kind(x):
 if x is None:return 'null'
 if isinstance(x,bool):return 'boolean'
 if isinstance(x,(int,float)):return 'number'
 if isinstance(x,str):return 'string'
 if isinstance(x,list):return 'array'
 return 'object'
def report(a,b):
 validate(a);validate(b);doc=json.loads(a);schema=json.loads(b)
 if not isinstance(doc,dict) or not isinstance(schema,dict) or set(schema)-ROOT or schema.get('type')!='object':raise ValueError('unsupported')
 props=schema.get('properties',{});req=schema.get('required',[]);extra=schema.get('additionalProperties',True)
 if not isinstance(props,dict) or len(props)>200 or len(doc)>1000 or not isinstance(req,list) or len(req)>200 or type(extra)!=bool:raise ValueError('unsupported')
 if any(not isinstance(k,str) or not k or len(k)>140 for k in req) or len(set(req))!=len(req):raise ValueError('required')
 if any(not isinstance(v,dict) or set(v)!={'type'} or not isinstance(v['type'],str) or v['type'] not in TYPES or not k or len(k)>140 for k,v in props.items()):raise ValueError('properties')
 missing=[k for k in req if k not in doc];wrong=[k for k,v in props.items() if k in doc and kind(doc[k])!=v['type']];unexpected=[k for k in doc if k not in props] if not extra else []
 result=f"Kontrola JSON według schematu: brak wymaganych pól {len(missing)}, błędne typy {len(wrong)}, niedozwolone dodatkowe pola {len(unexpected)}."
 for title,keys in [('brak',missing),('typ',wrong)]:
  for k in keys[:8]:
   if re.fullmatch(r'[A-Za-z0-9_.-]{1,64}',k):result+=f"\n• {title}: {k}"
 return result+"\nObsługiwany podzbiór: obiekt główny, properties.type, required, additionalProperties (true/false). Bez sprawdzania zagnieżdżonych wartości, bez odczytu zewnętrznych schematów i bez zapisu."
def run(ws,a,b):return report(ws.read(a),ws.read(b))
