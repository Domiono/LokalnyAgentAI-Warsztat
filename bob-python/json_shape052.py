"""Read-only comparison of JSON object keys and types, never show data values."""
import json,re
from json_format052 import validate
class Number(str):pass

def request(text):
 m=re.fullmatch(r"(?iu)porównaj\s+(?:strukturę|strukture|schemat)\s+(?:plików\s+|plikow\s+|json\s+)?([A-Za-z0-9_./-]{1,160}\.json)\s+(?:i|oraz)\s+([A-Za-z0-9_./-]{1,160}\.json)[?!]?",text.strip())
 if not m:m=re.fullmatch(r"(?iu)porownaj\s+(?:strukture|schemat)\s+(?:plikow\s+|json\s+)?([A-Za-z0-9_./-]{1,160}\.json)\s+(?:i|oraz)\s+([A-Za-z0-9_./-]{1,160}\.json)[?!]?",text.strip())
 return m.groups() if m else None

def shape(source):
 validate(source)
 tree=json.loads(source,parse_int=Number,parse_float=Number);out={}
 def walk(v,path,d):
  if d>64 or len(out)>=1000:raise ValueError("Struktura przekracza limit.")
  if isinstance(v,Number):t="liczba"
  elif isinstance(v,dict):t="obiekt"
  elif isinstance(v,list):t="tablica"
  elif isinstance(v,bool):t="logiczna"
  elif v is None:t="null"
  else:t="tekst"
  out[path]=t
  if t=="obiekt":
   for k,x in v.items():walk(x,path+"/"+k.replace("~","~0").replace("/","~1"),d+1)
 walk(tree,"",0);return out
def safe_label(s):
 return "".join(c if c.isprintable() else "?" for c in s)[:140] or "(korzeń)"
def report(a,b):
 x,y=shape(a),shape(b);missing=sorted(x.keys()-y.keys());added=sorted(y.keys()-x.keys());changed=sorted(p for p in x.keys()&y.keys() if x[p]!=y[p])
 rows=[f"Struktura JSON (pierwszy → drugi): usunięte ścieżki {len(missing)}, nowe {len(added)}, zmienione typy {len(changed)}."]
 for p in missing[:4]:rows.append("• brak w drugim: "+safe_label(p))
 for p in added[:4]:rows.append("• nowa: "+safe_label(p))
 for p in changed[:4]:rows.append("• typ: "+safe_label(p)+" — "+x[p]+" → "+y[p])
 if max(len(missing),len(added),len(changed))>4:rows.append("Wyświetlam tylko pierwsze przykłady.")
 rows.append("Porównałem klucze i typy, nie wartości ani zawartość tablic. Nie zmieniłem plików.")
 return "\n".join(rows)
def run(w,req):return report(w.read(req[0]),w.read(req[1]))
