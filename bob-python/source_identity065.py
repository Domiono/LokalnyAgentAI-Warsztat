"""Same-page declared canonical and site identity for cross-source provenance.
Canonical URL is never followed. Shared metadata is a syndication signal, not proof.
"""
import re
from urllib.parse import urljoin
from natural_chat import fold
HOLD="Najpierw wykonaj publiczny research z odczytanymi źródłami."
def collect(out,tag,attrs):
 if tag=="link" and "canonical" in (attrs.get("rel") or "").lower().split():
  key,value="canonical",attrs.get("href")
 elif tag=="meta" and (attrs.get("property") or "").lower()=="og:site_name":
  key,value="site_name",attrs.get("content")
 else:return
 entry=out.setdefault(key,{"values":[],"invalid":False})
 if not isinstance(value,str) or not value.strip() or len(value)>600:entry["invalid"]=True;return
 if value not in entry["values"]:
  if len(entry["values"])>=4:entry["invalid"]=True
  else:entry["values"].append(value)
def normalized(identity,url):
 from public_web import validate
 out={}
 for name,entry in identity.items():
  values=[];invalid=entry["invalid"]
  for raw in entry["values"]:
   if name=="canonical":
    try:
     if raw.strip().startswith("//"):raise ValueError("ambiguous protocol")
     value=urljoin(url,raw.strip());validate(value)
    except (ValueError,TypeError):invalid=True;continue
   else:
    value=" ".join(raw.split())
    if not 1<=len(value)<=120 or any(not(c.isalnum() or c in " .-_'&()") for c in value):invalid=True;continue
   if value not in values:values.append(value)
  out[name]={"values":values,"invalid":invalid}
 return out
def request(text):
 if not isinstance(text,str) or len(text)>120:return False
 return fold(text).rstrip(" .!?") in ("sprawdz pochodzenie zrodel","pokaz pochodzenie zrodel","czy te zrodla sa niezalezne","czy zrodla sa niezalezne","sprawdz niezaleznosc zrodel")
def single(identity,name):
 if not isinstance(identity,dict):return None
 entry=identity.get(name)
 if not isinstance(entry,dict) or entry.get("invalid") is not False:return None
 values=entry.get("values")
 if not isinstance(values,list) or len(values)!=1 or not isinstance(values[0],str):return None
 v=values[0]
 if name=="canonical":
  from public_web import validate
  try:validate(v)
  except (ValueError,TypeError):return None
 else:
  if not 1<=len(v)<=120 or any(not(c.isalnum() or c in " .-_'&()") for c in v):return None
 return v
def answer(a):
 from public_web import validate
 import source_links053
 if not isinstance(a,dict) or a.get("kind")!="research":return HOLD
 links=a.get("sources");rows=a.get("read_sources")
 if not isinstance(links,list) or not isinstance(rows,list) or not 1<=len(links)<=9 or len(links)!=len(rows) or len(source_links053.verified(a))!=len(links):return HOLD
 out=["Pochodzenie odczytanych źródeł: deklaracje metadanych, bez ponownego pobierania stron."]
 canonical={};names={}
 for i,(u,row) in enumerate(zip(links,rows),1):
  identity=row.get("source_identity065")
  c=single(identity,"canonical");n=single(identity,"site_name")
  out.extend([f"[S{i}] {u}", "Deklarowany adres kanoniczny: "+(c or "brak lub niejednoznaczny zapis"),"Deklarowana nazwa witryny: "+(n or "brak lub niejednoznaczny zapis")])
  if c:canonical.setdefault(validate(c),[]).append(i)
  if n:names.setdefault(fold(n),[]).append(i)
 signals=0
 for group in canonical.values():
  if len(group)>1:
   signals+=1;out.append("Wspólny deklarowany adres kanoniczny: "+", ".join(f"[S{i}]" for i in group)+". To sygnał wspólnego materiału, nie niezależne potwierdzenie.")
 for group in names.values():
  if len(group)>1:
   signals+=1;out.append("Wspólna deklarowana nazwa witryny: "+", ".join(f"[S{i}]" for i in group)+". Może wskazywać wspólnego wydawcę.")
 if not signals:out.append("Nie znalazłem wspólnych deklaracji. To nie dowodzi niezależności.")
 out.append("Nie otwierałem deklarowanych adresów kanonicznych. Metadane mogą być błędne.")
 return "\n".join(out)
