"""Public tabular comparison with explicit row and column keys.
Use complete visible rectangular tables; never infer merged/missing/truncated cells.
"""
import re,time,http.client
from urllib.parse import urlsplit
from natural_chat import fold
import public_web,web_search,research,research_pair062,research_refine061,research_stop059,page_evidence
HOLD="Podaj publiczny temat, nazwę wiersza i kolumny, np. „Porównaj tabele w internecie: Silnik Alfa; wiersz wersja podstawowa; kolumna pamięć”. Nie wysyłam prywatnego kontekstu."
PREFIX=re.compile(r"(?iu)^(?:porównaj|porownaj|sprawdź|sprawdz)\s+tabele\s+(?:w internecie|w sieci)\s*:")
PRIVATE=re.compile(r"\b(?:moj\w*|twoj\w*|nasz\w*|prywatn\w*|projekt\w*|plik\w*|dane|konto\w*|adres\w*|hasl\w*|bob|lokalnyagentai|token|pesel)\b")
def request(text):
 if not isinstance(text,str) or not PREFIX.match(text.strip()):return None
 if len(text)>230:return ()
 rest=PREFIX.sub("",text.strip(),count=1).rstrip(" .!?");bits=rest.split(";")
 if len(bits)!=3:return ()
 topic=bits[0].strip();m=re.fullmatch(r"(?iu)\s*wiersz\s+(.+)",bits[1]);n=re.fullmatch(r"(?iu)\s*kolumna\s+(.+)",bits[2])
 if not m or not n:return ()
 values=[research_pair062.safe(" ".join(v.split())) for v in (topic,m[1],n[1])]
 if not all(values) or any(PRIVATE.search(fold(v)) for v in values) or not research_refine061.safe(" ".join(values)):return ()
 return tuple(values)
def select(page,topic,row_name,column):
 # Establish topic from actual read page, not provider labels or snippets.
 topic_keys=page_evidence.local_keys(topic)
 if not topic_keys:return None
 page_text=[page.get("title","")]+(page.get("paragraphs") or page.get("evidence") or [])
 if not any(keys==topic_keys for keys,_,_ in page_evidence.matches(page_text,topic_keys)):return None
 capture=page.get("table_capture")
 if not isinstance(capture,dict) or capture.get("limited") is not False or capture.get("skipped")!=0:return None
 tables=capture.get("tables")
 if not isinstance(tables,list) or not 1<=len(tables)<=2:return None
 found=[]
 for t,rows in enumerate(tables,1):
  if not isinstance(rows,list) or not 2<=len(rows)<=8 or not all(isinstance(r,list) and 2<=len(r)<=6 and all(isinstance(v,str) and len(v)<=80 for v in r) for r in rows) or any(len(r)!=len(rows[0]) for r in rows):return None
  cols=[i for i,v in enumerate(rows[0]) if i>0 and fold(v)==fold(column)]
  if not cols:continue
  matches=[i for i,record in enumerate(rows[1:],1) if fold(record[0])==fold(row_name)]
  if not matches:continue
  if len(cols)!=1 or len(matches)!=1:return None
  i,j=matches[0],cols[0]
  if not rows[i][j].strip():return None
  found.append({"table":t,"row":i+1,"column":j+1,"header":rows[0][j],"row_label":rows[i][0],"value":rows[i][j]})
 return found[0] if len(found)==1 else None
def run(spec,progress=None,preview=None):
 if not spec:return HOLD,None
 topic,row_name,column=spec;q=" ".join(spec)
 research_stop059.begin();deadline=time.monotonic()+55
 if progress:progress("Szukam publicznych tabel…")
 try:found=web_search.search(q)
 except (ValueError,OSError,TimeoutError,http.client.HTTPException):found={}
 seen=set();hosts=set();blocked=set();rows=[];tries=0
 out=[f"{topic}: pierwszy wiersz tabeli — kolumna „{column}”, pierwsza kolumna — wiersz „{row_name}”. Porównuję dosłowne komórki z odczytanych tabel."]
 for candidate in research._ordered(found.get("links",[]) if isinstance(found,dict) else []):
  if tries>=5 or len(rows)>=3 or time.monotonic()>deadline:break
  url=candidate["url"];key=public_web.validate(url)
  if key in seen:continue
  seen.add(key);tries+=1;host=urlsplit(url).hostname.removeprefix("www.")
  if host in hosts or host in blocked:continue
  research_stop059.check()
  if progress:progress("Czytam tabele: "+host)
  try:
   page=public_web.read_url(url);a=page_evidence.anchor(page)
   if public_web.validate(a["url"])[0].removeprefix("www.")!=host:continue
  except public_web.RateLimit:blocked.add(host);continue
  except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError):continue
  research_stop059.check()
  cell=select(page,topic,row_name,column)
  if preview:preview({"url":a["url"],"title":page.get("title") or "Odczytana strona","text":("Potwierdzona komórka: "+cell["value"]) if cell else "Brak jednoznacznej kompletnej tabeli."})
  if not cell:continue
  hosts.add(host);saved={k:a[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065","table_capture") if k in a}
  # A cell is actual text for source-link verification but not a prose citation.
  saved.update(excerpts=[cell["value"]],citation_indexes=[],table_cell065=cell);rows.append(saved)
  out.append(f"[S{len(rows)}] {a['url']}\nTabela {cell['table']}, wiersz {cell['row']}, kolumna {cell['column']}: „{cell['value']}”")
 if len(rows)>=2:
  same=len({r["table_cell065"]["value"] for r in rows})==1
  out.append("Wartości mają identyczny zapis." if same else "Wartości różnią się zapisem; nie zakładam zgodności jednostek, dat ani znaczenia.")
 else:out.append("Nie mam dwóch jednoznacznych odczytów z różnych domen.")
 out.append("To widoczne komórki, nie pełne strony ani potwierdzona aktualność.")
 anchor={"kind":"research","sources":[r["url"] for r in rows],"read_sources":rows,"research_bundle":True,"table_research065":True} if rows else None
 return "\n".join(out),anchor
