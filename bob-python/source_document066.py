"""Read a named inert plain-text document linked by a confirmed numbered source."""
import re,http.client
from urllib.parse import urlsplit
import public_web,named_link055,research_stop059,page_evidence,capture_time053
HOLD="Najpierw wykonaj research z odczytanym źródłem S1 i podaj nazwę widocznego dokumentu tekstowego."
def request(text):
 if not isinstance(text,str) or len(text)>160:return None
 m=re.fullmatch(r"(?:przeczytaj|odczytaj|otworz) dokument\s+(.{1,100}?)\s+ze zrodla\s+s?(\d{1,2})",public_web.fold(text).strip().rstrip(" .!?"))
 return (int(m[2]),m[1].strip(' "„”')) if m else None
def follow(text):
 if not isinstance(text,str) or len(text)>150:return None
 pointer=re.fullmatch(r"(?iu)(?:znajdź|znajdz|wyszukaj|sprawdź|sprawdz) w dokumencie\s+(/[^\s]{1,120})",text.strip())
 if pointer:return pointer[1]
 m=re.fullmatch(r"(?:znajdz|wyszukaj|sprawdz) w dokumencie\s+(.{1,120})",public_web.fold(text).strip().rstrip(" .!?"))
 return m[1] if m else None
def capture(text):
 rows=[];limited=False
 for i,line in enumerate(text.replace("\r\n","\n").replace("\r","\n").split("\n"),1):
  if i>10000:limited=True;break
  v=" ".join(line.split())
  if not v:continue
  if len(v)>350 or any(ord(c)<32 or ord(c)==127 for c in v):limited=True;continue
  if len(rows)>=64:limited=True;break
  rows.append([i,v])
 return {"lines":rows,"limited":limited}
def choose(anchor,spec):
 if not spec or not isinstance(anchor,dict) or anchor.get("kind")!="research":return None,HOLD
 i,label=spec
 links=anchor.get("sources");rows=anchor.get("read_sources")
 if not isinstance(links,list) or not isinstance(rows,list) or not 1<=i<=min(3 if not anchor.get("research_bundle") else 9,len(links),len(rows)):return None,HOLD
 row=rows[i-1]
 if not isinstance(row,dict) or row.get("kind")!="web" or row.get("url")!=links[i-1] or not isinstance(row.get("excerpts"),list):return None,HOLD
 try:public_web.validate(row["url"])
 except (ValueError,TypeError):return None,HOLD
 url,error=named_link055.choose(row,label)
 if not url:return None,error
 if urlsplit(url).path.lower().endswith(".pdf"):return None,"Widoczny dokument PDF: "+url+". Nie mam bezpiecznego odczytu tekstu PDF na obu platformach; nie pobieram ani nie zgaduję jego treści."
 return url,None
def lines(anchor,query=None):
 import html_document068,json_document069
 if isinstance(anchor,dict) and json_document069.KEY in anchor:return json_document069.answer(anchor,query)
 if isinstance(anchor,dict) and html_document068.KEY in anchor:return html_document068.answer(anchor,query)
 if not isinstance(anchor,dict) or anchor.get("kind")!="web" or not isinstance(anchor.get("plain_document066"),dict):return "Najpierw przeczytaj wskazany dokument tekstowy."
 try:public_web.validate(anchor["url"])
 except (KeyError,ValueError,TypeError):return "Nie potwierdziłem źródła dokumentu."
 cap=anchor["plain_document066"];valid=[]
 for row in cap.get("lines",[])[:64]:
  if isinstance(row,list) and len(row)==2 and type(row[0]) is int and 1<=row[0]<=10000 and isinstance(row[1],str) and 1<=len(row[1])<=350:valid.append(row)
 if query:
  keys=page_evidence.local_keys(query)
  if not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return "Podaj do ośmiu konkretnych haseł."
  valid=[r for r in valid if any(found==keys for found,_,_ in page_evidence.matches([r[1]],keys))]
 if not valid:return "Nie potwierdziłem pasującego wiersza w zachowanym dokumencie. Nie oznacza to braku informacji w pełnym pliku."
 return "Dokument tekstowy, rzeczywiste numery wierszy: "+anchor["url"]+"\n"+"\n".join(f"[wiersz {n}] „{v}”" for n,v in valid[:8])+("\nOgraniczony zapis: maksymalnie 64 krótkie wiersze." if cap.get("limited") else "")+("\nPokazuję maksymalnie osiem wierszy." if len(valid)>8 else "")+("\nNie pobierałem dokumentu ponownie." if query else "")
def run(anchor,spec,progress=None,preview=None):
 target,error=choose(anchor,spec)
 if not target:return error,anchor
 research_stop059.begin();research_stop059.check()
 if progress:progress("Odczytuję wskazany dokument tekstowy…")
 try:
  result=public_web.read_url(target);research_stop059.check()
  if public_web.validate(target)[0].removeprefix("www.")!=public_web.validate(result["url"])[0].removeprefix("www."):raise ValueError("Niepotwierdzony tekst")
  import json_document069
  if json_document069.eligible(target):
   if result.get("url")!=target or not isinstance(result.get(json_document069.KEY),dict):raise ValueError("Niepotwierdzony dokument JSON")
   kept={"kind":"web","url":target,"host":public_web.validate(target)[0],"links":[],"excerpts":[],"read_at_epoch_ms":capture_time053.now_ms(),json_document069.KEY:result[json_document069.KEY]}
   if preview:preview({"url":target,"title":"Dokument JSON","text":"Odczytano rzeczywiste bezpieczne pola JSON."})
   return f"Dokument wskazany w źródle S{spec[0]}.\n"+lines(kept),kept
  if not result.get("plain_document066"):
   import html_document068
   kept=html_document068.capture(result) if html_document068.eligible(target) else None
   if kept is None:raise ValueError("Niepotwierdzony tekst")
   if preview:preview({"url":kept["url"],"title":"Dokument HTML","text":"Odczytano rzeczywiste widoczne sekcje HTML."})
   return f"Dokument wskazany w źródle S{spec[0]}.\n"+lines(kept),kept
  kept=page_evidence.anchor(result);kept["plain_document066"]=result["plain_document066"]
  answer=lines(kept)
  if preview:preview({"url":kept["url"],"title":"Dokument tekstowy","text":"Odczytano rzeczywisty dokument tekstowy."})
  return f"Dokument wskazany w źródle S{spec[0]}.\n"+answer,kept
 except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError):
  return "Nie potwierdziłem odczytu dokumentu jako zwykłego tekstu. Zachowuję poprzednie źródła.",anchor
