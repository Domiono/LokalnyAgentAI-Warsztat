"""Small visible, rectangular public HTML tables; no execution or inferred cells."""
from html.parser import HTMLParser
from evidence_blocks import SKIP,VOID,MAX_DEPTH,hidden_element
from natural_chat import fold
MAX_TABLES,MAX_ROWS,MAX_COLS,MAX_CELL=2,8,6,80
class Collector(HTMLParser):
 def __init__(self):
  super().__init__(convert_charrefs=True);self.stack=[];self.hidden=0;self.table=None;self.row=None;self.cell=None;self.tables=[];self.skipped=0;self.limited=False;self.header_scope075=[]
 def handle_starttag(self,tag,attrs):
  a=attrs if isinstance(attrs,dict) else dict(attrs)
  hidden=tag in SKIP or hidden_element(tag,a)
  if len(self.stack)>=MAX_DEPTH and tag not in VOID:raise ValueError("Dokument ma zbyt wiele zagnieżdżeń.")
  marker=(tag,hidden)
  if hidden:self.hidden+=1
  if tag not in VOID:self.stack.append(marker)
  if self.hidden:
   if self.table is not None and tag in ("td","th") and self.row is not None:self.table["bad"]=True
   if tag in VOID and hidden:self.hidden-=1
   return
  if tag=="table":
   if self.table is not None:self.table["bad"]=True;return
   if len(self.tables)>=MAX_TABLES:self.limited=True;return
   self.table={"rows":[],"bad":False,"depth":len(self.stack),"partial":False,"width":None,"first_scope075":True,"later_th075":False}
  elif tag=="tr" and self.table is not None:
   if self.row is not None:self.table["bad"]=True
   self.row=[]
  elif tag in ("td","th") and self.table is not None and self.row is not None:
   if self.cell is not None:self.table["bad"]=True
   if any(str(a.get(k,"1"))!="1" for k in ("rowspan","colspan")):self.table["bad"]=True
   if not self.table["rows"]:
    # Require explicit column scope, reject duplicate attributes; no inference
    # from a leading td or ordinary auto-scope th.
    explicit=tag=="th" and a.get("scope")=="col" and isinstance(attrs,list) and [k for k,_ in attrs].count("scope")==1
    self.table["first_scope075"] &= explicit
   elif tag=="th":self.table["later_th075"]=True
   self.cell=[];self.cell_size=0
  elif tag=="br" and self.cell is not None:self.handle_data(" ")
 def handle_data(self,data):
  if self.cell is not None and not self.hidden and self.cell_size<400:
   chunk=data[:400-self.cell_size]
   self.cell.append(chunk);self.cell_size+=len(chunk)
 def handle_endtag(self,tag):
  if tag in VOID:return
  idx=next((i for i in range(len(self.stack)-1,-1,-1) if self.stack[i][0]==tag),None)
  if idx is None:return
  if not self.hidden and self.table is not None:
   if tag in ("td","th") and self.cell is not None and self.row is not None:
    value=" ".join(" ".join(self.cell).split());self.cell=None
    if len(value)>MAX_CELL:self.table["partial"]=True
    if len(self.row)>=MAX_COLS:self.table["bad"]=True
    else:self.row.append(value[:MAX_CELL])
   elif tag=="tr" and self.row is not None:
    if self.cell is not None or not self.row:self.table["bad"]=True;self.cell=None
    if self.table["width"] is None:self.table["width"]=len(self.row)
    elif len(self.row)!=self.table["width"]:self.table["bad"]=True
    if len(self.table["rows"])<MAX_ROWS:self.table["rows"].append(self.row)
    else:self.table["partial"]=True
    self.row=None
   elif tag=="table" and idx+1==self.table["depth"]:
    rows=self.table["rows"]
    if self.table["bad"] or self.row is not None or self.cell is not None or len(rows)<2 or not rows[0] or len(rows[0])<2 or any(len(row)!=len(rows[0]) for row in rows):self.skipped+=1
    else:
     self.tables.append(rows);self.limited|=self.table["partial"]
     if self.table["first_scope075"] and not self.table["later_th075"] and not self.table["partial"]:self.header_scope075.append(len(self.tables))
    self.table=None;self.row=None;self.cell=None
  for _,hidden in self.stack[idx:]:self.hidden-=int(hidden)
  del self.stack[idx:]
 def capture(self):
  result={"tables":self.tables,"skipped":self.skipped+int(self.table is not None),"limited":self.limited}
  if self.header_scope075:result["header_scope075"]=self.header_scope075
  return result
def extract(raw):
 if not isinstance(raw,bytes) or len(raw)>2*1024*1024:return {"tables":[],"skipped":0,"limited":True}
 if b"<table" not in raw.lower():return {"tables":[],"skipped":0,"limited":False}
 p=Collector();p.feed(raw.decode("utf-8","replace"));return p.capture()
def requested(text):
 return fold(text).rstrip(" ?!.") in ("pokaz tabele z tej strony","pokaz tabele odczytanej strony","odczytaj tabelki z tej strony")
def result(a):
 if not isinstance(a,dict) or a.get("kind")!="web" or not isinstance(a.get("table_capture"),dict):return "Najpierw odczytaj publiczną stronę, potem poproś o zapisane tabele."
 from public_web import validate
 try:validate(a["url"])
 except (KeyError,ValueError,TypeError):return "Nie potwierdziłem źródła tabel."
 saved=a["table_capture"];tables=saved.get("tables",[])
 if not isinstance(tables,list):return "Nie potwierdziłem zapisanych tabel."
 out=[]
 for rows in tables[:MAX_TABLES]:
  if not isinstance(rows,list) or not 2<=len(rows)<=MAX_ROWS or not all(isinstance(row,list) and 2<=len(row)<=MAX_COLS and all(isinstance(c,str) and len(c)<=MAX_CELL for c in row) for row in rows) or any(len(row)!=len(rows[0]) for row in rows):continue
  out.append("\n".join(" | ".join(c.replace("|","∣") for c in row) for row in rows))
 if not out:return "Nie znalazłem prostych, prostokątnych tabel w zapisanym odczycie. Złożone lub dynamiczne tabele mogły zostać pominięte.\nŹródło: "+a["url"]
 answer="Zapisane tabele (bez ponownego pobierania):"
 for i,t in enumerate(out,1):answer+=f"\nTabela {i}:\n"+t
 if saved.get("limited") or saved.get("skipped"):answer+="\nCzęść tabel, wierszy lub dłuższych komórek pominięto."
 return answer+"\nŹródło: "+a["url"]
