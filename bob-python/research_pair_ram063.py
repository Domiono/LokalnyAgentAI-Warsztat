"""Compute a difference only from consistent explicitly labelled minimum RAM passages."""
import re
from decimal import Decimal
from natural_chat import fold
import research_pair062 as pair,research_audit059 as audit,public_web
HOLD="Nie potwierdziłem porównywalnego minimum RAM dla obu tematów. Potrzebuję osobnych odczytanych źródeł z jednoznaczną wartością i tą samą jednostką (GB albo GiB). Nie zgaduję."
N=r"([0-9]{1,4}(?:[.,][0-9]{1,2})?)\s*(gb|gib)\b"
PAT=re.compile(r"\b(?:minimum(?: ram| pamieci ram)|minimaln[aejy] (?:pamiec )?ram)\s*[:=]?\s*"+N+r"(?:\s+ram\b)?|\bminimum(?: of)?\s+"+N+r"\s+ram\b")
def request(t,a):
 t=" ".join(fold(t).split()).rstrip(" .!?")
 return t in ("ktory wymaga wiecej ram i o ile","o ile wiecej ram potrzebuje jeden od drugiego","porownaj minimalne wymagania ram","jaka jest roznica minimalnego ram")
def extract(s):
 t=fold(s)
 if re.search(r"\b(?:vram|video ram|gpu memory|pamiec graficzna|recommended|zalecan\w*)\b",t):return None
 if len(re.findall(N,t))!=1:return None
 matches=list(PAT.finditer(t))
 if len(matches)!=1:return None
 m=matches[0];value=Decimal((m[1] or m[3]).replace(",","."));unit=(m[2] or m[4])
 return (value,unit) if Decimal(".1")<=value<=Decimal(4096) else None
def pretty(v):return format(v.normalize(),"f")
def answer(a):
 try:
  if not isinstance(a,dict) or a.get("kind")!="research" or a.get("research_pair062") is not True:return HOLD
  topics=a["research_pair_topics062"];links=a["sources"];rows=a["read_sources"]
  if len(topics)!=2 or not all(pair.safe(t) for t in topics) or fold(topics[0])==fold(topics[1]) or not 2<=len(links)<=4 or len(links)!=len(rows):return HOLD
  values=[set(),set()];ids=[[],[]];urls=[set(),set()]
  for i,(url,row) in enumerate(zip(links,rows),1):
   if row.get("url")!=url or type(row.get("research_pair_side063")) is not int or row["research_pair_side063"] not in (0,1):return HOLD
   public_web.validate(url);side=row["research_pair_side063"];urls[side].add(url)
   for quote in audit.quoted(row):
    if not pair.words(topics[side])<=pair.words(quote):continue
    metric=extract(quote)
    if metric:values[side].add(metric);ids[side].append(i)
  if urls[0]&urls[1] or any(len(v)!=1 for v in values):return HOLD
  x,unit=next(iter(values[0]));y,other=next(iter(values[1]))
  if unit!=other:return HOLD
  unit="GiB" if unit=="gib" else "GB"
  out=[f"{topics[0]}: minimum {pretty(x)} {unit} "+", ".join(f"[S{i}]" for i in sorted(set(ids[0]))),f"{topics[1]}: minimum {pretty(y)} {unit} "+", ".join(f"[S{i}]" for i in sorted(set(ids[1])))]
  out.append(f"Różnica minimum RAM: {pretty(abs(x-y))} {unit}. "+(topics[0 if x>y else 1]+" wymaga więcej według tych fragmentów." if x!=y else "Wartości są równe."))
  out.append("To arytmetyka na zapisanych wymaganiach, nie pomiar zużycia pamięci ani test zgodności urządzenia.")
  return "\n".join(out)
 except (ValueError,TypeError,KeyError,AttributeError,ArithmeticError):return HOLD
