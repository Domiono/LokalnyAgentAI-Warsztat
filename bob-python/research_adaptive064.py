"""Answer natural factual questions with criterion-aware searches and automatic bounded retry."""
import re
from natural_chat import fold
import research,research_more054,research_pair062 as pair,research_stop059,public_web
from urllib.parse import urlsplit
HOLD="Podaj jeden publiczny produkt, program lub temat. Nie wysyłam prywatnego kontekstu ani nie zgaduję."
CRITERIA={
 "price":("cena","cena koszt","pricing cost",("cena","ceny","koszt","cost","price","pricing","free","bezpłatny","darmowy")),
 "license":("licencja","licencja warunki","license terms",("licencja","licencji","license","licence")),
 "requirements":("wymagania sprzętowe","wymagania sprzętowe","system requirements",("system requirements","minimum requirements","wymagania sprzętowe","wymagania systemowe","minimum ram","minimalna pamięć ram")),
}
PREFIXES=(
 ("price",r"(?:ile kosztuje|jaka jest cena) (.+)"),
 ("license",r"(?:jaka jest licencja|jaką licencję ma|jaka licencje ma) (.+)"),
 ("requirements",r"(?:jakie wymagania(?: sprzętowe| sprzetowe| systemowe)? ma|jakie są wymagania(?: sprzętowe| sprzetowe| systemowe)?|jakie sa wymagania(?: sprzętowe| sprzetowe| systemowe)?) (.+)"),
)
def request(text):
 if not isinstance(text,str) or len(text)>180:return None
 # Explicit recency belongs to the existing current proof pipeline.
 import current_research066
 if current_research066.request(text) is not None:return None
 t=" ".join(text.strip().rstrip(" .!?").split())
 if any(ch in t for ch in ",;") or re.search(r"(?iu)\b(?:oraz|i ile|i jaka|i jakie|a ile)\b",t):return None
 for kind,pattern in PREFIXES:
  m=re.fullmatch(pattern,t,re.IGNORECASE)
  if m:
   topic=pair.safe(m[1].strip())
   if not topic or re.search(r"\b(?:bob|lokalnyagentai|mnie|mam|plik\w*|projekt\w*|adres\w*|konto\w*)\b",fold(topic)):return ()
   return topic,kind
 return None
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 topic,kind=spec
 label,pl,en,aliases=CRITERIA[kind]
 queries=[topic+" "+pl,topic+" "+en]
 if any(not research.explicit_read_query("Przeszukaj internet "+q) for q in queries):return HOLD,None
 out=[f"{topic} — {label}. Sprawdzam odczytane fragmenty, nie same wyniki wyszukiwarki."]
 links=[];rows=[];hosts=set();seen=[];attempts=0
 for q in queries:
  if len(hosts)>=2:break
  research_stop059.check();attempts+=1
  if progress:progress("Szukam według kryterium: "+label if attempts==1 else "Za mało odczytów, sprawdzam inne zapytanie…")
  _,found,read=research.run(q,q,progress=progress,preview=preview,exclude=seen)
  research_stop059.check()
  for url,row in zip(found,read):
   try:public_web.validate(url)
   except (ValueError,TypeError):continue
   if url in seen:continue
   seen.append(url)
   if not isinstance(row,dict) or row.get("url")!=url:continue
   host=(urlsplit(url).hostname or "").lower().removeprefix("www.")
   if host in hosts:continue
   quote=pair.quote(row,topic,aliases)
   if not quote:continue
   hosts.add(host);links.append(url)
   saved={k:row[k] for k in ("kind","url","read_at_epoch_ms") if k in row}
   saved.update(excerpts=[quote],citation_indexes=[0]);rows.append(saved)
   out.append(f"[S{len(links)}] {url}\n• „{quote}”")
   if len(hosts)>=2:break
 if not links:
  out.append("Nie potwierdziłem fragmentu odpowiadającego tematowi i kryterium. Nie zgaduję.")
 elif len(hosts)==1:
  out.append("Mam tylko jeden pasujący odczyt; nie potwierdziłem go na innej domenie.")
 else:out.append("Mam dwa pasujące odczyty z różnych domen; nie oznacza to niezależności ani kompletnej weryfikacji.")
 out.append(f"Liczba prób wyszukiwania: {attempts}. To zachowane fragmenty, nie pełna ocena aktualności.")
 anchor=research_more054.anchor(queries[0],links,rows,seen,attempts)
 anchor["research_topic061"]=topic
 anchor["adaptive_criterion064"]=kind
 return "\n".join(out),anchor
