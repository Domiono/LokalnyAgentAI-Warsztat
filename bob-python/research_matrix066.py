"""Natural public comparisons with a bounded entity x criterion evidence matrix.
Read only as many searches as necessary, reuse indexed body from earlier cells.
No model verdict, snippet evidence, or unsourced ranking.
"""
import re
import source_links053,page_evidence,public_web,research,research_audit059,research_numbers066,research_pair062 as pair,research_stop059,web_terms059
from natural_chat import fold
HOLD="Podaj dwa publiczne tematy i najwyżej dwa kryteria albo trzy tematy i jedno wspólne kryterium. Nie wysyłam prywatnego kontekstu."
THREE="#matrix3_069"
PREFIXES=(r"czym różnią się",r"czym roznia sie",r"jakie są różnice między",r"jakie sa roznice miedzy",r"czym różni się",r"czym rozni sie",r"jak wypada",r"co jest lepsze",r"który jest lepszy",r"ktory jest lepszy",r"porównaj",r"porownaj",r"zestaw")
START=re.compile(r"(?iu)^(?:"+"|".join(PREFIXES)+r")\s+")
SEP=re.compile(r"(?iu)\s+(?:i|oraz|czy|od|a|na tle)\s+")
CRITERIA=re.compile(r"(?iu)\s+(?:pod względem|pod wzgledem|pod kątem|pod katem|jeśli chodzi o|jesli chodzi o)\s+")
BLOCK=re.compile(r"\b(?:bob|lokalnyagentai|prywatn\w*|konto\w*|adres\w*|telefon\w*|moj\w*|twoj\w*|nasz\w*|pesel|token|password|hasl\w*)\b")
def safe(s):
 return pair.safe(s) if s and not BLOCK.search(fold(s)) else None
def request(text):
 if not isinstance(text,str):return None
 t=text.strip()
 import research_compare053,pypi_compat063
 if research_compare053.request(text) is not None or pypi_compat063.request(text) is not None:return None
 # Preserve specialized package/version comparisons, including future
 # explicit grammar variants. Bare imperative comparisons are ambiguous;
 # only route them here when a public criterion is actually specified.
 if re.match(r"^(?:porownaj|zestaw) (?:publiczn\w* )?(?:wersje|wydania|pakietu)\b",fold(t)):return None
 explicit=pair.PREFIX.match(t);start=START.match(t)
 if start and fold(start[0]).strip() in ("porownaj","zestaw") and not explicit and not CRITERIA.search(t):return None
 # The old specialized two-criterion route retains its established behavior.
 # Only intercept explicit comparisons it cannot represent, e.g. license + SVG export.
 if explicit:
  rest=t[explicit.end():].strip().rstrip(" .!?")
 elif start:rest=t[start.end():].rstrip(" .!?")
 elif CRITERIA.search(t) and SEP.search(t) and not re.search(r"^(?:napisz|stworz|zrob|napraw|zmien|sprawdz|przeczytaj|odczytaj|wygeneruj|wykonaj|usun|pokaz)\b",fold(t)):rest=t.rstrip(" .!?")
 else:return None
 if len(t)>240:return ()
 bits=CRITERIA.split(rest)
 if len(bits)>2:return ()
 subjects=SEP.split(bits[0]);facets=re.split(r"(?iu)\s+(?:i|oraz)\s+|\s*;\s*",bits[1]) if len(bits)==2 else []
 # A bounded three-subject plan shares the established per-cell executor,
 # keeping a single explicit criterion and no more than three searches.
 three=re.split(r"(?iu)\s*,\s*(?:(?:i|oraz)\s+)?|\s+(?:i|oraz)\s+",bits[0])
 if len(three)>=3 and facets:
  if len(three)!=3 or len(facets)!=1:return ()
  topics=[safe(" ".join(x.split())) for x in three];f=safe(" ".join(facets[0].split()))
  if not all(topics) or not f or len(set(map(fold,[*topics,f])))!=4:return ()
  if any(re.search(r"\b(?:plik\w*|projekt\w*|folder\w*|repozytori\w*)\b",fold(t)) for t in topics):return ()
  if any(not page_evidence.local_keys(t) or len(page_evidence.local_keys(t+" "+f))>page_evidence.MAX_QUERY_TERMS for t in topics) or not page_evidence.local_keys(f):return ()
  return (THREE,*topics,f)
 if explicit:
  from research_multifacet063 import FACETS
  if len(facets)<2 or len(facets)==2 and all(fold(x) in FACETS for x in facets):return None
 if len(subjects)!=2 or len(facets)>2:
  if start and fold(start[0]).strip() in ("porownaj","zestaw") and not explicit:return None
  return ()
 topics=[safe(" ".join(x.split())) for x in subjects];criteria=[safe(" ".join(x.split())) for x in facets]
 if not all(topics) or not all(criteria) or len(set(map(fold,topics+criteria)))!=len(topics+criteria):return ()
 if any(re.search(r"\b(?:plik\w*|projekt\w*|folder\w*|repozytori\w*)\b",fold(t)) for t in topics):return ()
 if any(not page_evidence.local_keys(t) or len(page_evidence.local_keys(t))>page_evidence.MAX_QUERY_TERMS for t in topics+criteria):return ()
 if any(len(page_evidence.local_keys(t+" "+f))>page_evidence.MAX_QUERY_TERMS for t in topics for f in criteria):return ()
 return (*topics,*criteria)
def cell_quote(row,topic,aliases):
 for value in research_audit059.passages(row):
  if not 30<=len(value)<=350:continue
  words=web_terms059.local_words(value)
  for alias in aliases:
   q=topic+(" "+alias if alias else "")
   keys=page_evidence.local_keys(q)
   if len(keys)>page_evidence.MAX_QUERY_TERMS:continue
   exact,similar=web_terms059.match(keys,words,local=True)
   if keys and exact|similar==keys and research_numbers066.permits(value,research_numbers066.constraints(q)):return value
 return None
def follow(text,anchor):
 if not isinstance(anchor,dict) or anchor.get("kind")!="research" or not isinstance(anchor.get("natural_matrix066"),list):return None
 import research_pair_follow062 as follow062
 f=follow062.request(text,{"kind":"research","research_pair062":True})
 if f is None:return None
 topics=list(dict.fromkeys(c.get("topic") for c in anchor["natural_matrix066"] if isinstance(c,dict) and isinstance(c.get("topic"),str)))
 f=safe(f)
 if len(topics) not in (2,3) or not f or any(not safe(t) or len(page_evidence.local_keys(t+" "+f))>page_evidence.MAX_QUERY_TERMS for t in topics):return ()
 if len(topics)==3:return (THREE,*topics,f)
 return (*topics,f)

def run(spec,progress=None,preview=None,prior=None):
 if not spec:return HOLD,None
 if spec[0]==THREE:
  if len(spec)!=5:return HOLD,None
  topics=list(spec[1:4]);facets=[spec[4]]
 else:
  topics=list(spec[:2]);facets=list(spec[2:]) or [""]
 out=["Porównuję publiczne tematy: "+", ".join(topics[:-1])+" i "+topics[-1]+". Nie wybieram zwycięzcy bez dowodów."]
 cache={};rows={};order=[];seen=[];covered=searches=0;cells=[]
 if prior is not None:
  old=research_audit059._sources(prior)
  if old:
   for _,row,parts in old:
    if parts:cache[public_web.validate(row["url"])]=(row["url"],row)
   # Old captures are reused if sufficient, but missing body may be fetched again.
  out.append("Najpierw sprawdzam zachowane odczyty; wyszukuję tylko brakujące pola. Numery S dotyczą tego zestawienia.")
 def choose(topic,aliases):
  for key,(url,row) in cache.items():
   quote=cell_quote(row,topic,aliases)
   if not quote:continue
   if key in rows and quote not in research_audit059.quoted(rows[key]) and len(rows[key]["citation_indexes"])>=3:continue
   return key,url,row,quote
  return None
 for f in facets:
  criterion=f or "ogólny opis"
  query_f,aliases=pair.facet(f) if f else ("",("",))
  out.append("\nKryterium: "+criterion)
  for topic in topics:
   research_stop059.check()
   q=topic+(" "+query_f if query_f else "")
   match=choose(topic,aliases)
   if match is None:
    searches+=1
    if progress:progress("Porównuję: "+topic+" — "+criterion)
    def show(e):
     if preview:preview({**e,"title":topic+" — "+criterion+" — "+e.get("title",""),"text":e.get("text","").replace("źródło [S","odczyt [R")})
    _,links,read=research.run(q,q,progress=progress,preview=show,exclude=seen,prefer_full=True)
    research_stop059.check()
    for url,row in zip(links,read):
     try:key=public_web.validate(url)
     except (ValueError,TypeError):continue
     if key in rows or url in seen or not isinstance(row,dict) or row.get("url")!=url:continue
     cache[key]=(url,row);seen.append(url)
    match=choose(topic,aliases)
   if match is None:
    out.append(topic+": brak pasującego odczytu. Nie zgaduję.");cells.append({"topic":topic,"criterion":criterion,"source":0});continue
   key,url,row,quote=match
   if key not in rows:
    saved={k:row[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065") if k in row};parts=research_audit059.passages(row)[:32]
    if quote not in parts:parts=([quote]+parts)[:32]
    saved.update(excerpts=parts,citation_indexes=[],body_indexes=list(range(len(parts))));rows[key]=saved;order.append(key)
   saved=rows[key]
   pos=saved["excerpts"].index(quote)
   if pos not in saved["citation_indexes"]:saved["citation_indexes"].append(pos)
   index=order.index(key)+1;covered+=1;cells.append({"topic":topic,"criterion":criterion,"source":index})
   out.append(f"{topic} [S{index}] {url}\n• „{quote}”")
 out.append(f"Pola z pasującym odczytem: {covered}/{len(topics)*len(facets)}. Liczba wyszukiwań: {searches}.")
 if covered>len(rows):out.append("Wspólne numery S oznaczają ten sam odczyt, nie niezależne potwierdzenie.")
 out.append("To zestawienie literalnych fragmentów; różnice i przewagę można ocenić tylko przy porównywalnym kontekście. Brak odczytu nie oznacza braku cechy.")
 anchor={"kind":"research","sources":[rows[k]["url"] for k in order],"read_sources":[rows[k] for k in order],"research_bundle":True,"natural_matrix066":cells} if rows else None
 return "\n".join(out),anchor
