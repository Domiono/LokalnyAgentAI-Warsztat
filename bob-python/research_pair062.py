"""Two explicit public-topic searches, comparable evidence rather than guessed winner."""
import re
import research,research_refine061,research_audit059,research_stop059,public_web
from natural_chat import fold
HOLD="Podaj dwa różne publiczne tematy i wspólne kryterium, np. „Porównaj w internecie Godot i Unity pod kątem licencji”. Nie wysyłam prywatnego kontekstu."
PREFIX=re.compile(r"(?iu)^(?:porównaj|porownaj|zestaw)\s+(?:mi\s+)?(?:w\s+internecie|w\s+sieci)\b")
PAT=re.compile(r"(?iu)(?:porównaj|porownaj|zestaw)\s+(?:mi\s+)?(?:w\s+internecie|w\s+sieci)\s+(.{2,65}?)\s+(?:i|oraz|z)\s+(.{2,65}?)\s+(?:pod\s+kątem|pod\s+katem|według|wedlug)\s+(.{2,65})")
FACETS={"licencji":("license",("license","licence","licencja","licencji")),"licencja":("license",("license","licence","licencja","licencji")),"ceny":("price",("price","pricing","cost","cena","koszt")),"kosztow":("price",("price","pricing","cost","cena","koszt")),"wymagan sprzetowych":("system requirements",("system requirements","wymagania sprzetowe","minimum requirements"))}
def safe(q):
 return research_refine061.safe(q) if re.fullmatch(r"[\w .+()-]{2,65}",q,re.UNICODE) and not re.search(r"(?i)\b(?:moj\w*|twoj\w*|nasz\w*|konto|prywatn\w*|dane|hasl\w*)\b",fold(q)) else None
def request(text):
 if not isinstance(text,str) or not PREFIX.match(text.strip()):return None
 if len(text)>240:return ()
 m=PAT.fullmatch(text.strip().rstrip(" .!?"))
 if not m:return ()
 a,b,f=(safe(" ".join(x.split())) for x in m.groups())
 if not a or not b or not f or fold(a)==fold(b):return ()
 return a,b,f
def words(t):return set(re.findall(r"[a-z0-9]+",fold(t)))
def facet(f):
 return FACETS.get(fold(f),(f,(f,)))
def quote(row,topic,aliases):
 keys=words(topic)
 for value in research_audit059.passages(row):
  # A visible contiguous quote must contain topic plus criterion. No result snippets.
  tokens=value.split()
  for at in range(len(tokens)):
   chunk=" ".join(tokens[at:at+22])
   w=words(chunk)
   if len(chunk)>=30 and len(chunk)<=350 and keys<=w and any(words(x)<=w for x in aliases):return chunk
 return None
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 a,b,f=spec;query_facet,aliases=facet(f)
 if any(not research_refine061.safe(x+" "+query_facet) for x in (a,b)):return HOLD,None
 out=[f"Porównanie publicznych tematów: {a} i {b}. Kryterium: {f}.", "Szukam osobno dla obu tematów, nie wybieram zwycięzcy bez dowodów."]
 links=[];rows=[];counts=[];shared=False
 for side,topic in enumerate((a,b)):
  research_stop059.check()
  if progress:progress("Porównuję publiczny temat: "+topic)
  q=topic+" "+query_facet
  # Preserve real preview, mark which search it came from. Final S numbers are assigned below.
  def show(event):
   if preview:preview({**event,"title":topic+" — "+event.get("title",""),"text":event.get("text","").replace("źródło [S","odczyt [R")})
  _,found,read=research.run(q,q,progress=progress,preview=show)
  research_stop059.check()
  out.append("\n"+topic+":")
  count=0
  for url,row in zip(found,read):
   if count>=2:break
   if not isinstance(row,dict) or row.get("url")!=url:continue
   try:public_web.validate(url)
   except (ValueError,TypeError):continue
   val=quote(row,topic,aliases)
   if not val:continue
   shared|=url in links;links.append(url)
   saved={k:row[k] for k in ("kind","url","read_at_epoch_ms") if k in row}
   saved.update(excerpts=[val],citation_indexes=[0],research_pair_side063=side);rows.append(saved);count+=1
   out.append(f"[S{len(links)}] {url}\n• „{val}”")
  counts.append(count)
  if not count:out.append("Nie znalazłem odczytanego fragmentu zawierającego temat i wspólne kryterium. Nie zgaduję.")
 if all(counts):out.append("Oba tematy mają odczytane fragmenty z kryterium. To dowody tekstowe, nie gwarancja prawdziwości ani kompletna ocena przewagi.")
 else:out.append("Porównanie niepełne: nie mam wystarczających dowodów dla obu stron.")
 if shared:out.append("Co najmniej jeden adres pojawił się po obu stronach; nie jest to niezależne potwierdzenie.")
 evidence={"kind":"research","sources":links,"read_sources":rows,"research_bundle":True,"research_pair062":True,"research_pair_topics062":[a,b],"research_pair_facet062":f} if links else None
 return "\n".join(out),evidence
