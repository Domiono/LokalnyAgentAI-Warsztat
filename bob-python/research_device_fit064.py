"""Private, local comparison of user/device RAM to saved public minimum requirements."""
import re
from decimal import Decimal
from natural_chat import fold
import public_web,research_pair062 as pair,research_pair_ram063 as ram,research_audit059 as audit
HOLD="Najpierw wyszukaj jednoznaczne wymagania RAM programu lub porównaj dwa programy. Nie wysyłam parametrów urządzenia do internetu."
GIB=Decimal(1024**3);GB=Decimal(10**9)
LIVE=("czy moj ram wystarczy","czy wystarczy mi ram","sprawdz czy mam wystarczajaco ram","sprawdz czy wolna pamiec ram wystarczy")
PAT=re.compile(r"(?:mam ([0-9]{1,4}(?:[.,][0-9]{1,3})?) (gb|gib) (?:wolnego )?ram(?:-u)?[, ]+czy (?:mi )?wystarczy(?: do tego)?|czy wystarczy(?: mi)? ([0-9]{1,4}(?:[.,][0-9]{1,3})?) (gb|gib) (?:wolnego )?ram(?:-u)?(?: do tego)?)")
def request(text):
 if not isinstance(text,str) or len(text)>150:return None
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if t in LIVE:return ("live",None)
 m=PAT.fullmatch(t)
 if not m:return None
 v=Decimal((m[1] or m[3]).replace(",","."));u=m[2] or m[4]
 return ("given",v*(GIB if u=="gib" else GB)) if Decimal(".001")<=v<=Decimal(4096) else ("invalid",None)
def fmt(v):return f"{v/GIB:.2f}"
def answer(a,req,live=None):
 if req[0]=="invalid":return "Podaj dodatnią ilość wolnego RAM-u (GB lub GiB)."
 try:
  if not isinstance(a,dict) or a.get("kind")!="research":return HOLD
  if a.get("research_pair062") is True:
   topics=a["research_pair_topics062"]
   if len(topics)!=2 or fold(topics[0])==fold(topics[1]):return HOLD
  elif a.get("adaptive_criterion064")=="requirements":
   topics=[a["research_topic061"]]
  else:return HOLD
  if not all(pair.safe(t) for t in topics):return HOLD
  urls,rows=a["sources"],a["read_sources"]
  if not 1<=len(urls)==len(rows)<=4:return HOLD
  values=[{} for _ in topics];seen={}
  for i,(u,row) in enumerate(zip(urls,rows),1):
   if row.get("url")!=u:return HOLD
   key=public_web.validate(u)
   side=row.get("research_pair_side063") if len(topics)==2 else 0
   if type(side) is not int or not 0<=side<len(topics):return HOLD
   if key in seen and seen[key]!=side:return HOLD
   seen[key]=side
   for q in audit.quoted(row):
    if not pair.words(topics[side])<=pair.words(q):continue
    metric=ram.extract(q)
    if metric:
     v,unit=metric
     b=v*(GIB if unit=="gib" else GB)
     values[side].setdefault(b,set()).add(i)
  if not any(values):return HOLD
  amount=Decimal(live) if req[0]=="live" and live is not None else req[1]
  if amount is None or amount<=0:return "Nie odczytałem dostępnej pamięci RAM. Podaj np. „Mam 5 GB wolnego RAM, czy wystarczy?”"
  out=[f"{'Odczyt systemu' if req[0]=='live' else 'Podana ilość pamięci'}: {fmt(amount)} GiB ({amount/GB:.2f} GB). Porównuję lokalnie."]
  for topic,data in zip(topics,values):
   if len(data)!=1:
    out.append(topic+": "+("sprzeczne wymagania w odczytach" if data else "brak jednoznacznego minimum RAM")+". Nie oceniam.")
    continue
   need,ids=next(iter(data.items()));gap=amount-need
   delta="<0.01" if gap and abs(gap)/GIB<Decimal(".01") else fmt(abs(gap))
   result="równe minimum" if gap==0 else ("zapas "+delta+" GiB" if gap>0 else "brakuje "+delta+" GiB")
   out.append(f"{topic}: {result}; odczytane minimum {fmt(need)} GiB ("+f"{need/GB:.2f} GB). "+", ".join(f"[S{i}]" for i in sorted(ids)))
  out.append("To porównanie dostępnej pamięci z zapisanym minimum z dokumentacji/strony, nie test uruchomienia. Minimum może dotyczyć całkowitego RAM-u; nie sprawdziłem procesora, GPU, systemu ani rzeczywistego zużycia.")
  return "\n".join(out)
 except (TypeError,ValueError,KeyError,AttributeError,ArithmeticError):return HOLD
