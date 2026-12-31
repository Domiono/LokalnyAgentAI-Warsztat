"""Public software platform compatibility: explicit body claims, scoped follow-up and conflict hold."""
import re
from natural_chat import fold
from urllib.parse import urlsplit
import public_web,research,research_pair062 as pair,research_more054,research_audit059,research_stop059
HOLD="Podaj nazwę jednego publicznego programu i system, np. „Czy Godot działa na Androidzie?”. Nie wysyłam prywatnego kontekstu."
PLAT={"androidzie":"Android","android":"Android","windowsie":"Windows","windows":"Windows","linuxie":"Linux","linux":"Linux","macos":"macOS"}
PRESENT=r"(?:dziala na|jest dostepny na|obsluguje|supports|runs on|is available on)"
ABSENT=r"(?:nie dziala na|nie jest dostepny na|nie obsluguje|does not support|does not run on|is not available on)"
def topic_ok(t):
 return pair.safe(t) and not re.search(r"\b(?:bob|lokalnyagentai|mnie|mam|plik\w*|projekt\w*|adres\w*|konto\w*)\b",fold(t))
def request(text,a):
 if not isinstance(text,str) or len(text)>150:return None
 t=" ".join(text.strip().rstrip(" .!?").split())
 m=re.fullmatch(r"(?iu)czy (.{2,65}?) (?:działa|dziala|jest dostępny|jest dostepny) na (Androidzie|Android|Windowsie|Windows|Linuxie|Linux|macOS)",t)
 if m:
  topic=m[1];return (topic,PLAT[m[2].lower()]) if topic_ok(topic) else ()
 m=re.fullmatch(r"(?iu)a na (Androidzie|Android|Windowsie|Windows|Linuxie|Linux|macOS)(?: też| tez)?",t)
 if m:
  topic=a.get("platform_topic064") if isinstance(a,dict) and a.get("kind")=="research" else None
  return (topic,PLAT[m[1].lower()]) if isinstance(topic,str) and topic_ok(topic) else ()
 return None
def claims(row,topic,platform):
 # Do not interpret mentions, conditions, app exports, support for other platform
 # or qualified/ranged claims. Require a whole simple sentence.
 os_pattern={"Android":r"android(?:zie|a)?","Windows":r"windows(?:ie|a)?","Linux":r"linux(?:ie|a)?","macOS":"macos"}[platform]
 base=re.escape(fold(topic))+r"\s+"
 out=[]
 for p in research_audit059.passages(row):
  # Literal contiguous sentence (preserve text and punctuation).
  for q in re.split(r"(?<=[.!?])\s+",p):
   qt=q.strip();t=" ".join(fold(qt).split()).rstrip(".!")
   if not 12<=len(qt)<=350 or qt.endswith("?"):continue
   if re.fullmatch(base+ABSENT+r"\s+"+os_pattern,t):value="no"
   elif re.fullmatch(base+PRESENT+r"\s+"+os_pattern,t):value="yes"
   else:continue
   if (value,qt) not in out:out.append((value,qt))
   if len(out)==3:return out
 return out
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 topic,platform=spec
 queries=[topic+" "+platform+" obsluga systemu",topic+" "+platform+" supported platforms"]
 if any(not research.explicit_read_query("Przeszukaj internet "+q) for q in queries):return HOLD,None
 links=[];rows=[];hosts=set();seen=[];values=set();attempts=0
 out=[f"{topic} na {platform}: sprawdzam wyraźne deklaracje obsługi systemu."]
 for q in queries:
  if len(hosts)>=2:break
  research_stop059.check();attempts+=1
  if progress:progress("Sprawdzam obsługę "+platform if attempts==1 else "Za mało deklaracji, sprawdzam inne zapytanie…")
  _,found,read=research.run(q,q,progress=progress,preview=preview,exclude=seen)
  research_stop059.check()
  for u,row in zip(found,read):
   try:public_web.validate(u)
   except (ValueError,TypeError):continue
   if u in seen:continue
   seen.append(u);host=(urlsplit(u).hostname or "").lower().removeprefix("www.")
   if host in hosts or not isinstance(row,dict) or row.get("url")!=u:continue
   c=claims(row,topic,platform)
   if not c:continue
   hosts.add(host);links.append(u)
   saved={k:row[k] for k in ("kind","url","read_at_epoch_ms") if k in row};saved.update(excerpts=[x[1] for x in c],citation_indexes=list(range(len(c))));rows.append(saved)
   out.append(f"[S{len(links)}] {u}")
   for value,quote in c:values.add(value);out.append("• „"+quote+"”")
   if len(hosts)>=2:break
 if not values:out.append("Nie znalazłem jednoznacznej deklaracji obsługi. Nie zgaduję.")
 elif len(values)>1:out.append("Odczytane deklaracje są sprzeczne. Nie potwierdzam zgodności.")
 elif values=={"yes"}:out.append("Odczytane źródło lub źródła deklarują obsługę tego systemu.")
 else:out.append("Odczytane źródło lub źródła deklarują brak obsługi tego systemu.")
 if len(hosts)==1:out.append("Tylko jedna domena z jednoznaczną deklaracją.")
 out.append("To deklaracje z zachowanych fragmentów, nie test instalacji ani gwarancja obsługi konkretnej wersji systemu lub sprzętu.")
 a=research_more054.anchor(queries[0],links,rows,seen,attempts);a.update(platform_topic064=topic,platform064=platform,research_topic061=topic)
 return "\n".join(out),a
