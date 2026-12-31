"""Public verification of a user-supplied statement, not an inferred personal context.
Exact whole short sentences may support or contradict; weaker matches remain excerpts.
"""
import re
from natural_chat import fold
from urllib.parse import urlsplit
import public_web,research,research_audit059,research_refine061,research_stop059,page_evidence
HOLD="Podaj jedno krótkie publiczne stwierdzenie, np. „Sprawdź w internecie, czy Silnik Alfa obsługuje format XYZ”. Nie wysyłam prywatnego kontekstu."
PREFIX=re.compile(r"(?iu)^(?:sprawdź|sprawdz|zweryfikuj)\s+(?:mi\s+)?(?:w internecie|w sieci)[, :]+czy\s+")
VERBS={"dziala","obsluguje","wspiera","zawiera","ma","jest","dopuszcza","oferuje"}
PRIVATE=re.compile(r"\b(?:bob|lokalnyagentai|projekt\w*|plik\w*|konto\w*|adres\w*|telefon\w*|moj\w*|twoj\w*|nasz\w*|prywatn\w*|mnie|mam|hasl\w*|dane|pesel|token)\b")
QUALIFIERS={"nie","lub","albo","oraz","jesli","jezeli","gdy","tylko","moze","czasami","prawdopodobnie","raczej","podobno","wedlug","nigdy","zawsze"}
def request(text):
 if not isinstance(text,str) or not PREFIX.match(text.strip()):return None
 if len(text)>180:return ()
 claim=PREFIX.sub("",text.strip(),count=1).rstrip(" .!?")
 claim=" ".join(claim.split());plain=fold(claim)
 if not re.fullmatch(r"[a-z0-9][a-z0-9 -]{8,130}",plain) or PRIVATE.search(plain) or not research_refine061.safe(claim):return ()
 words=plain.split();positions=[i for i,w in enumerate(words) if w in VERBS]
 if not 4<=len(words)<=12 or len(positions)!=1 or not 1<=positions[0]<len(words)-1 or QUALIFIERS.intersection(words):return ()
 return claim,positions[0]
def classify(body,claim,idx):
 # Entire short paragraph; never a substring with omitted qualifiers.
 if not isinstance(body,str) or not 12<=len(body)<=350:return None
 line=fold(body)
 if line.endswith("..."):return None
 line=line.removesuffix(".").strip()
 if not re.fullmatch(r"[a-z0-9 -]+",line):return None
 words=fold(claim).split()
 if line==" ".join(words):return "yes"
 if line==" ".join(words[:idx]+["nie"]+words[idx:]):return "no"
 return None
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 claim,idx=spec;words=claim.split()
 queries=[claim, " ".join(words[:idx]+words[idx+1:])]
 seen=[];rows=[];weak067=[];hosts=set();polarities=set();out=["Sprawdzam publiczne stwierdzenie: "+claim+". Nie rozstrzygam na podstawie samych wyników wyszukiwarki."]
 keys=page_evidence.local_keys(claim)
 for n,q in enumerate(queries):
  if len(hosts)>=2:break
  research_stop059.check()
  if not research_refine061.safe(q):continue
  if progress:progress("Szukam pełnych deklaracji." if n==0 else "Szukam po temacie i przedmiocie stwierdzenia.")
  def observed(e):
   if preview:preview({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")})
  _,urls,read=research.run(claim,q,progress=progress,preview=observed,exclude=seen)
  for url,row in zip(urls,read):
   research_stop059.check()
   try:public_web.validate(url)
   except (ValueError,TypeError):continue
   if url in seen or not isinstance(row,dict) or row.get("url")!=url:continue
   seen.append(url);host=(urlsplit(url).hostname or "").lower().removeprefix("www.")
   if host in hosts:continue
   passages=research_audit059.passages(row)
   from research_conflicts066 import polarity
   direct=[(polarity(v,claim,idx),v) for v in passages if polarity(v,claim,idx)]
   if direct:
    # Preserve both contradictory claims in one page, not cherry-pick.
    unique=dict(direct);chosen=list(unique.values());status=set(unique)
   else:
    chosen=[v for matched,_,v in page_evidence.matches(passages,keys) if matched==keys][:1]
    status=set()
   if not chosen:continue
   saved={k:row[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065") if k in row}
   saved.update(excerpts=chosen,citation_indexes=list(range(len(chosen))))
   if not status:
    weak067.append((host,saved,chosen));continue
   rows.append(saved);hosts.add(host);polarities.update(status)
   label="sprzeczne deklaracje w jednym odczycie" if len(status)>1 else "dosłownie zgodne stwierdzenie" if "yes" in status else "dosłownie przeciwne stwierdzenie" if "no" in status else "pasujące słowa, bez rozstrzygnięcia"
   out.append(f"[S{len(rows)}] {url} — {label}\n"+"\n".join("• „"+v+"”" for v in chosen))
   if len(hosts)>=2:break
 for host,saved,chosen in weak067:
  if len(hosts)>=2:break
  if host in hosts:continue
  rows.append(saved);hosts.add(host)
  out.append(f"[S{len(rows)}] {saved['url']} — pasujące słowa, bez rozstrzygnięcia\n"+"\n".join("• „"+v+"”" for v in chosen))
 if weak067:out.append("Pełne deklaracje mają pierwszeństwo przed fragmentami zawierającymi tylko pasujące słowa.")
 if len(polarities)>1:out.append("Odczytane deklaracje są sprzeczne. Nie rozstrzygam, która jest prawdziwa.")
 elif polarities:out.append("Znalazłem dosłowną deklarację "+("zgodną" if "yes" in polarities else "przeciwną")+", ale nie jest to dowód prawdziwości ani kompletnej aktualności.")
 else:out.append("Nie znalazłem jednoznacznej dosłownej deklaracji. Nie zgaduję odpowiedzi tak/nie.")
 if len(hosts)<2:out.append("Brakuje drugiego pasującego odczytu z innej domeny.")
 else:out.append("Dwie odczytane domeny; niezależność wydawców niepotwierdzona.")
 anchor={"kind":"research","sources":[r["url"] for r in rows],"read_sources":rows,"research_bundle":True,"research_claim065":True} if rows else None
 return "\n".join(out),anchor
