"""One user-initiated investigation of arbitrary, explicitly named public facets.
Only saved body excerpts count; shared URLs retain a single citation number.
No model inference, project context, or automatic disclosure of private data.
"""
import re
from urllib.parse import urlsplit
import public_web,research,research_audit059,research_refine061,research_pair062,research_stop059,web_terms059
from natural_chat import fold

HOLD="Podaj publiczny temat oraz od dwóch do trzech zagadnień, np. „Zbadaj w internecie Godot: wydajność renderowania; kompatybilność Android”. Nie wysyłam prywatnego kontekstu."
PREFIX=re.compile(r"(?iu)^(?:zbadaj|przeanalizuj|sprawdź dokładnie|sprawdz dokladnie)\s+(?:mi\s+)?(?:w internecie|w sieci)\s+")
STOP={"czy","jak","jaki","jaka","jakie","ile","kiedy","gdzie","dlaczego","co","jest","sa","ma","mozna","sie","tego","ten","tym","oraz","dla","pod","katem","temat","tematu","informacje"}
PRIVATE=re.compile(r"\b(?:bob|lokalnyagentai|projekt\w*|plik\w*|konto\w*|adres\w*|telefon\w*|moj\w*|twoj\w*|nasz\w*|prywatn\w*|mnie|mam|hasl\w*|dane|pesel|token)\b")
def terms(text):
 return research_pair062.words(text)-STOP
def safe(text):
 t=research_pair062.safe(" ".join(text.strip(" .!?").split()))
 return t if t and not PRIVATE.search(fold(t)) and terms(t) else None
def request(text):
 if not isinstance(text,str) or not PREFIX.match(text.strip()):return None
 if len(text)>300:return ()
 rest=PREFIX.sub("",text.strip(),count=1)
 if rest.count(":")!=1:return ()
 topic,facets=rest.split(":")
 a=safe(topic);fs=[safe(x) for x in facets.split(";")]
 if not a or not 2<=len(fs)<=3 or not all(fs):return ()
 if len({fold(f) for f in fs})!=len(fs):return ()
 if any(not (terms(f)-terms(a)) or not research_refine061.safe(a+" "+f) for f in fs):return ()
 return a,*fs
def relevant(row,topic,facet):
 needed=terms(topic)|terms(facet)
 for body in research_audit059.passages(row):
  if not 30<=len(body)<=350:continue
  exact,similar=web_terms059.match(needed,research_pair062.words(body))
  if exact|similar==needed:return body
 return None
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 topic,*facets=spec
 rows={};sources=[];out=[f"Publiczny research: {topic}. Zbadałem osobno każde zagadnienie z polecenia; fragmenty nie są gwarancją prawdziwości."]
 checked=0;seen=[];cache={}
 for i,facet in enumerate(facets,1):
  research_stop059.check()
  if progress:progress(f"Sprawdzam zagadnienie {i}/{len(facets)}: {facet}")
  q=topic+" "+facet
  def show(event):
   if preview:preview({**event,"title":f"{i}/{len(facets)} — "+event.get("title",""),"text":event.get("text","").replace("źródło [S","odczyt [R")})
  _,found,read=research.run(q,q,progress=progress,preview=show,exclude=seen)
  research_stop059.check()
  for url,row in zip(found,read):
   try:key=public_web.validate(url)
   except (ValueError,TypeError):continue
   if key in cache or not isinstance(row,dict) or row.get("url")!=url:continue
   cache[key]=(url,row);seen.append(url)
  out.append("\n"+facet+":")
  hosts=set()
  for key,(url,row) in cache.items():
   host=(urlsplit(url).hostname or "").lower().removeprefix("www.")
   if host in hosts:continue
   quote=relevant(row,topic,facet)
   if not quote:continue
   hosts.add(host)
   if key not in rows:
    saved={k:row[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065") if k in row}
    saved.update(excerpts=[],citation_indexes=[]);rows[key]=saved;sources.append(key)
   saved=rows[key]
   if quote not in saved["excerpts"]:
    saved["citation_indexes"].append(len(saved["excerpts"]));saved["excerpts"].append(quote)
   out.append(f"[S{sources.index(key)+1}] {url}\n• „{quote}”")
   if len(hosts)>=2:break
  if hosts:
   checked+=1
   out.append("Dwie różne domeny; niezależność niepotwierdzona." if len(hosts)>1 else "Jeden pasujący odczyt; nie mam drugiej domeny.")
  else:out.append("Brak pasującego odczytanego tekstu. Nie zgaduję.")
 out.append(f"Zagadnienia z pasującym tekstem: {checked}/{len(facets)}. Nieznalezione informacje pozostają niewyjaśnione.")
 anchor=None
 if sources:
  links=[rows[k]["url"] for k in sources];values=[rows[k] for k in sources]
  anchor={"kind":"research","sources":links,"read_sources":values,"research_bundle":True,"research_investigation065":True}
 return "\n".join(out),anchor
