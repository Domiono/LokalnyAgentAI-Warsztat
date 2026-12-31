"""Research a topical subset of the immediately read public RSS/Atom channel."""
import re
from natural_chat import fold
import public_web,research,research_audit059,research_refine061,research_stop059,page_evidence,feed_links058,research_numbers066
HOLD="Najpierw odczytaj publiczny kanał RSS/Atom i podaj konkretny temat wiadomości. Nie zgaduję na podstawie samych nagłówków."
def request(text):
 if not isinstance(text,str) or len(text)>180:return None
 match=re.fullmatch(r"(?:sprawdz|przeczytaj|przejrzyj)\s+(?:wiadomosci|artykuly|wpisy)\s+o\s+(.+?)\s+z\s+tego\s+kanalu",fold(text).strip().rstrip(" .!?"))
 return match[1].strip() if match else None
def run(a,q,progress=None,preview=None):
 q=research_refine061.safe(q)
 keys=page_evidence.local_keys(q) if q else set()
 links=feed_links058.links(a)
 if not q or not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS or not links:return HOLD,a
 chosen=[]
 for entry in links:
  label=a["links"][entry["number"]-1].get("label","")
  if not isinstance(label,str):continue
  matches=page_evidence.matches([label],keys)
  chosen.append((len(matches[0][0]) if matches else 0,entry["number"],entry["url"],label))
 chosen.sort(key=lambda x:(-x[0],x[1]));chosen=chosen[:3]
 if not chosen:return HOLD,a
 if progress:progress("Sprawdzam rzeczywiste artykuły z odczytanego kanału…")
 def observe(e):
  if preview:preview({**e,"text":e.get("text","").replace("źródło [S","odczyt [R")})
 _,urls,rows=research.run(q,q,search=lambda _:{"provider":"Artykuły z zapisanego kanału, bez ogólnej wyszukiwarki","links":[{"url":u,"label":label} for _,_,u,label in chosen]},progress=progress,preview=observe,prefer_full=True)
 research_stop059.check()
 out=["Sprawdziłem artykuły z odczytanego kanału (do trzech wskazanych pozycji), bez ogólnej wyszukiwarki. Nagłówki służyły tylko do wyboru stron."]
 kept=[]
 for url,row in zip(urls,rows):
  position=next((n for _,n,u,_ in chosen if public_web.validate(u)==public_web.validate(url)),None)
  if position is None or row.get("url")!=url:continue
  numbers=research_numbers066.constraints(q);full=[v for found,_,v in page_evidence.matches(research_audit059.passages(row),keys) if found==keys and research_numbers066.permits(v,numbers)][:2]
  if not full:continue
  saved={k:row[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065","links") if k in row}
  saved.update(excerpts=full,citation_indexes=list(range(len(full))));kept.append(saved)
  out.append(f"[S{len(kept)}] {url} — pozycja {position} kanału\n"+"\n".join("• „"+v+"”" for v in full))
 if not kept:return "\n".join(out+["Nie potwierdziłem pasującego tekstu. To nie znaczy, że w całym kanale nie ma informacji."]),a
 out.append("To rzeczywisty tekst wybranych artykułów, nie potwierdzenie pełnej aktualności kanału.")
 return "\n".join(out),{"kind":"research","sources":[v["url"] for v in kept],"read_sources":kept,"research_bundle":True,"feed_origin067":a["query"],"compare_topic067":q}
