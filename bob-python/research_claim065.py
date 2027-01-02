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
def _identity(row):
 import source_identity065
 data=row.get("source_identity065")
 name=source_identity065.single(data,"site_name")
 canonical=source_identity065.single(data,"canonical")
 return (public_web.fold(name) if name else None,public_web.validate(canonical) if canonical else None)
def _related(a,b):
 x,y=_identity(a),_identity(b)
 return any(v is not None and v==y[i] for i,v in enumerate(x))
def _claim_texts(row):
 # Exact normalized body declarations, not snippets or site metadata.
 # A repeated sentence across domains is not distinct corroboration.
 return {fold(v).removesuffix(".").strip() for v in row.get("excerpts",[]) if isinstance(v,str)}
def _old_enough(direct):
 polarity=set().union(*(r[2] for r in direct)) if direct else set()
 return len(polarity)>1 or any(a[0]!=b[0] and not _related(a[1],b[1]) for i,a in enumerate(direct) for b in direct[i+1:])
def _enough(direct):
 polarity=set().union(*(r[2] for r in direct)) if direct else set()
 if len(polarity)>1:return True
 return any(a[0]!=b[0] and not _related(a[1],b[1]) and _claim_texts(a[1]).isdisjoint(_claim_texts(b[1])) for i,a in enumerate(direct) for b in direct[i+1:])
def _pick(direct):
 # Evaluate all bounded actual reads before choosing; never truncate away
 # an observed opposing declaration merely because two domains came first.
 if len(direct)<=3:return direct
 chosen=[0];polarity=set(direct[0][2])
 for i,r in enumerate(direct[1:],1):
  if r[2]-polarity:chosen.append(i);polarity.update(r[2]);break
 for i,r in enumerate(direct[1:],1):
  if i not in chosen and all(r[0]!=direct[j][0] and not _related(r[1],direct[j][1]) for j in chosen):chosen.append(i);break
 for i in range(len(direct)):
  if len(chosen)>=3:break
  if i not in chosen:chosen.append(i)
 return [direct[i] for i in sorted(chosen[:3])]
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 claim,idx=spec;words=claim.split()
 queries=[claim, " ".join(words[:idx]+words[idx+1:])]
 seen=[];direct_rows=[];weak067=[];out=["Sprawdzam publiczne stwierdzenie: "+claim+". Nie rozstrzygam na podstawie samych wyników wyszukiwarki."]
 keys=page_evidence.local_keys(claim)
 first_general=False
 def observe_first(result):
  nonlocal first_general
  # The general parser constructs this provider label itself; fallback
  # returns a distinct scope/label. Unknown metadata cannot widen scope.
  first_general=isinstance(result,dict) and result.get("scope") is None and result.get("provider")=="Publiczne wyniki DuckDuckGo (HTML, bez logowania)"
 for n,q in enumerate(queries):
  if _enough(direct_rows):break
  research_stop059.check()
  if not research_refine061.safe(q):continue
  if progress:progress("Szukam pełnych deklaracji." if n==0 else "Szukam po temacie i przedmiocie stwierdzenia.")
  def observed(e):
   if preview:preview({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")})
  # Only the newly admitted copy-triggered complementary query differs
  # from legacy behavior: same known general scope, one request, no fallback.
  copy_extra=n==1 and _old_enough(direct_rows)
  if copy_extra and not first_general:
   out.append("Powtórzony tekst nie wystarcza do dodatkowego odczytu w potwierdzonym zakresie. Nie zmieniam źródła wyszukiwania.")
   break
  if copy_extra:
   import web_search
   answer,urls,read=research.run(claim,q,search=web_search.general_html,progress=progress,preview=observed,exclude=seen)
  elif n==0:
   answer,urls,read=research.run(claim,q,progress=progress,preview=observed,exclude=seen,search_observer=observe_first)
  else:
   answer,urls,read=research.run(claim,q,progress=progress,preview=observed,exclude=seen)
  for url,row in zip(urls,read):
   research_stop059.check()
   try:public_web.validate(url)
   except (ValueError,TypeError):continue
   if url in seen or not isinstance(row,dict) or row.get("url")!=url:continue
   seen.append(url);host=(urlsplit(url).hostname or "").lower().removeprefix("www.")
   passages=research_audit059.passages(row)
   from research_conflicts066 import polarity
   direct=[(polarity(v,claim,idx),v) for v in passages if polarity(v,claim,idx)]
   if direct:
    unique=dict(direct);chosen=list(unique.values());status=set(unique)
   else:
    chosen=[v for matched,_,v in page_evidence.matches(passages,keys) if matched==keys][:1]
    status=set()
   if not chosen:continue
   saved={k:row[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065") if k in row}
   saved.update(excerpts=chosen,citation_indexes=list(range(len(chosen))))
   (direct_rows if status else weak067).append((host,saved,status))
  # No automatic repeat of failed/limited providers.
  if "Nie udało mi się uzyskać wyników" in answer or ("Nieudane: limit" in answer and "Nieudane: limit 0, błąd odczytu 0," not in answer):
   out.append("Nie potwierdziłem dalszych odczytów w dostępnym zakresie. Nie ponawiam automatycznie.")
   break
 selected=_pick(direct_rows)
 hosts={r[0] for r in selected};polarities=set().union(*(r[2] for r in selected)) if selected else set()
 for item in weak067:
  if len(selected)>=3 or len(hosts)>=2:break
  if item[0] not in hosts:selected.append(item);hosts.add(item[0])
 rows=[]
 for host,saved,status in selected:
  rows.append(saved)
  label="sprzeczne deklaracje w jednym odczycie" if len(status)>1 else "dosłownie zgodne stwierdzenie" if "yes" in status else "dosłownie przeciwne stwierdzenie" if "no" in status else "pasujące słowa, bez rozstrzygnięcia"
  out.append(f"[S{len(rows)}] {saved['url']} — {label}\n"+"\n".join("• „"+v+"”" for v in saved["excerpts"]))
 for i,(host,a,status) in enumerate(selected,1):
  for j,(other,b,otherstatus) in enumerate(selected[i:],i+1):
   if _related(a,b):out.append(f"Deklarowane wspólne pochodzenie [S{i}] i [S{j}]. Nie liczę go jako niezależne potwierdzenie.")
   if status and otherstatus and set(a["excerpts"])&set(b["excerpts"]):out.append(f"Powtórzony dosłowny tekst [S{i}] i [S{j}].")
 if weak067:out.append("Pełne deklaracje mają pierwszeństwo przed fragmentami zawierającymi tylko pasujące słowa.")
 if len(polarities)>1:out.append("Odczytane deklaracje są sprzeczne. Nie rozstrzygam, która jest prawdziwa.")
 elif polarities:out.append("Znalazłem dosłowną deklarację "+("zgodną" if "yes" in polarities else "przeciwną")+", ale nie jest to dowód prawdziwości ani kompletnej aktualności.")
 else:out.append("Nie znalazłem jednoznacznej dosłownej deklaracji. Nie zgaduję odpowiedzi tak/nie.")
 if len(hosts)<2:out.append("Brakuje drugiego pasującego odczytu z innej domeny.")
 elif len(hosts)==2:out.append("Dwie odczytane domeny; niezależność wydawców niepotwierdzona.")
 else:out.append(f"{len(hosts)} odczytane domeny; niezależność wydawców niepotwierdzona.")
 anchor={"kind":"research","sources":[r["url"] for r in rows],"read_sources":rows,"research_bundle":True,"research_claim065":True} if rows else None
 return "\n".join(out),anchor
