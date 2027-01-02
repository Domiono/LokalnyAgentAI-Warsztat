"""Conservative project-bound direct PNG chat artifact fit. No engine, external writes, or remote provider."""
import re, json, hashlib, base64, zlib, unicodedata
from physical_png076 import fit, MAX_BYTES
HOLD="Nie zmieniłem obrazu. Wskaż jedno bezpośrednio przygotowane lokalne PNG z tego projektu i dokładne dwa wymiary w mm. Mogę dopasować płótno bez przycinania, rozciągania i zmiany pikseli; mapy PBR, modele, odnośniki i niejednoznaczne wcześniejsze wyniki pomijam."
PRODUCERS={
 "board":("comparison_png","Zestawienie PNG "),
 "resize":("resized_png","Przygotowałem kopię PNG "),
 "crop":("resized_png","Przygotowałem przyciętą kopię PNG "),
 "physical":("physical_png076","Wymiary zamierzone "),
}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def receipt(chat,raw,producer):
 kind,_=PRODUCERS[producer]
 return {"kind":kind,"physical_source076":{"project":chat.project_key(),"sha256":sha(raw),"producer":producer}}
def fold(s):
 return "".join(c for c in unicodedata.normalize("NFKD",s.casefold().replace("ł","l")) if not unicodedata.combining(c))
def request(text):
 if not isinstance(text,str):return None
 t=fold(text.strip())
 # Broad enough to HOLD a visibly mixed physical edit, narrow enough not
 # to intercept unrelated dimensions, geometry, text, ordinary image tools.
 if not re.search(r"\bmm\b",t) or not re.search(r"\bdopasuj\b",t) or not re.search(r"\b(?:obraz\w*|zdjec\w*|png|wczesniejsz\w*)\b",t):return None
 ref=r"(?:te\s+wczesniejsza(?:\s+(?:wersje|grafike))?|wczesniejszy\s+obraz|ostatni\s+(?:obraz|png)|ostatnie\s+zdjecie|pierwszy\s+obraz|drugi\s+obraz)"
 m=re.fullmatch(r"(?:tylko\s+)?dopasuj\s+("+ref+r")\s+do\s+(\d{1,4})\s*[x×]\s*(\d{1,4})\s*mm(?:\s+jako\s+png|\.\s*png\s+moze\s+byc)?[.!?]?",t)
 if not m:return False
 r=m[1];selection="last" if r.startswith("ostatni") else "second" if r.startswith("drugi") else "first"
 w,h=int(m[2]),int(m[3])
 return (selection,w,h) if 1<=w<=1000 and 1<=h<=1000 else False
def rows(chat):
 # Include aliases and preview-backed archives as obstacles, never silently
 # walk past a newer unsupported image. Do not fetch any image bytes here.
 return chat.db.execute("""
 SELECT m.id,m.content,a.detail,r.source_id,p.url,p.archive IS NOT NULL,length(p.png)
 FROM chat_messages m LEFT JOIN chat_media_refs r ON r.message_id=m.id
 JOIN chat_media p ON p.message_id=COALESCE(r.source_id,m.id)
 LEFT JOIN chat_anchors a ON a.message_id=m.id
 WHERE m.role='assistant' AND m.id>(SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1)
 AND m.id IN (SELECT id FROM chat_messages ORDER BY id DESC LIMIT 40)
 AND p.png IS NOT NULL ORDER BY m.id
 """).fetchall()
def bound(chat,row):
 mid,caption,detail,alias,url,archive,size=row
 if alias is not None or url is not None or archive or type(size) is not int or not 33<=size<=MAX_BYTES:raise ValueError("not direct image")
 a=json.loads(detail);r=a.get("physical_source076");k=r.get("producer") if isinstance(r,dict) else None
 if k not in PRODUCERS or set(r)!={"project","sha256","producer"}:raise ValueError("source receipt")
 kind,prefix=PRODUCERS[k]
 if a.get("kind")!=kind or not caption.startswith(prefix) or r["project"]!=chat.project_key() or not isinstance(r["sha256"],str) or not re.fullmatch("[a-f0-9]{64}",r["sha256"]):raise ValueError("source owner")
 return r["sha256"]
def direct(chat,row):
 digest=bound(chat,row);mid=row[0]
 data=chat.db.execute("SELECT png FROM chat_media WHERE message_id=? AND typeof(png)='blob' AND length(png) BETWEEN 33 AND ? AND url IS NULL AND archive IS NULL",(mid,MAX_BYTES)).fetchone()
 if not data or sha(data[0])!=digest:raise ValueError("stale source bytes")
 return mid,data[0],digest
def select(chat,selection):
 rr=rows(chat)
 if not rr:raise ValueError("absent")
 if selection in ("first","second"):
  if len(rr)!=2:raise ValueError("ambiguous ordinal")
  # Both candidates must be independently exact/scoped/direct, including
  # the non-selected reference that establishes the earlier/later relation.
  a,b=(direct(chat,x) for x in rr)
  if a[2]==b[2]:raise ValueError("ambiguous repeat")
  chosen=a if selection=="first" else b
 else:chosen=direct(chat,rr[-1])
 return (*chosen,rr)
def _record_user(chat,text):
 import personal_memory,project_read
 chat.add("user","[Pominięto prywatny zakres]" if personal_memory.sensitive(text) or project_read.scrub(text)!=text else text)
def handle(chat,text):
 parsed=request(text)
 if parsed is None:return None
 # No source selection or publication for a mixed/ambiguous request.
 if parsed is False:
  _record_user(chat,text);return chat.result(HOLD)
 selection,mw,mh=parsed
 try:
  owner=chat.project_key();mid,raw,digest,prior=select(chat,selection)
  result,info=fit(raw,mw,mh)
  # Existing browser preview supports at most 2048 pixels in either direction.
  if max(info["output_px"])>2048:raise ValueError("preview bound")
  if chat.project_key()!=owner or select(chat,selection)!=(mid,raw,digest,prior):raise ValueError("stale history")
 except (ValueError,TypeError,KeyError,AttributeError,OSError,zlib.error):
  _record_user(chat,text);return chat.result(HOLD)
 # Existing single-threaded chat owner/transaction path; no project file write.
 _record_user(chat,text)
 # A retained result may have fallen out of the 40-row history on append.
 try:
  current_mid,current_raw,current_digest,_=select(chat,selection)
  if (current_mid,current_raw,current_digest)!=(mid,raw,digest) or chat.project_key()!=owner:raise ValueError("stale after append")
 except (ValueError,TypeError,KeyError,AttributeError,OSError):return chat.result(HOLD)
 tw,th=info["output_px"];l,t,r,b=info["padding"];ppm=info["ppm"]
 answer=f"Wymiary zamierzone {mw} × {mh} mm. Przygotowałem osobną kopię PNG {tw} × {th} px, gęstość {ppm} px/m (metadane pHYs). Przezroczyste marginesy: lewy {l}, górny {t}, prawy {r}, dolny {b} px. Piksele źródłowe zachowane bez przycinania, skalowania ani przeprojektowania. Oryginał bez zmian. Rozmiar wydruku zależy od programu i ustawień drukarki."
 a=receipt(chat,result,"physical");a.update({"source_id":mid,"source_sha256":digest,"result_sha256":sha(result),**info})
 return chat.result(answer,anchor=a,photo_image=base64.b64encode(result).decode("ascii"))
