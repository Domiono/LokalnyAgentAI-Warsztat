"""Public inert JSON document; bounded safe scalar observations, exact pointers."""
import re
import public_web,page_evidence,json_values057,research_report068
KEY="json_document069"
CAP=65536
MAX=64
def eligible(url):
 try:return public_web.validate(url)[1].lower().endswith(".json")
 except (ValueError,TypeError):return False
def safe_scalar(path,kind,value):
 if not path or json_values057.safe_label(path)!=path:return None
 if kind in ("object","array"):return None
 if kind=="number":v=format(value,"f")
 elif kind=="boolean":v="true" if value else "false"
 elif kind=="null":v="null"
 elif kind=="string":v=value
 else:return None
 if len(v)>160 or any(ord(c)<32 or ord(c)==127 for c in v) or not research_report068.safe(v):return None
 return [path,kind,v]
def capture(text):
 if len(text.encode("utf-8"))>CAP:raise ValueError("JSON przekracza limit")
 records=json_values057.records(text);rows=[];omitted=0
 for path,(kind,value) in sorted(records.items()):
  if kind in ("object","array"):continue
  row=safe_scalar(path,kind,value)
  if row is None or len(rows)>=MAX:omitted+=1;continue
  rows.append(row)
 if not rows:raise ValueError("Brak bezpiecznych pól JSON")
 return {"fields":rows,"omitted":omitted}
def matches(path,q):
 if q.startswith("/"):return path==q
 keys=page_evidence.local_keys(q)
 if not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return False
 words=re.sub(r"(?<=[a-z0-9])(?=[A-Z])"," ",path).replace("/"," ").replace("_"," ").replace("-"," ")
 return any(found==keys for found,_,_ in page_evidence.matches([words],keys))
def answer(a,q=None):
 if not isinstance(a,dict) or a.get("kind")!="web" or not eligible(a.get("url")) or not isinstance(a.get(KEY),dict):return "Najpierw przeczytaj wskazany dokument JSON."
 cap=a[KEY];rows=cap.get("fields")
 if not isinstance(rows,list) or not 1<=len(rows)<=MAX:return "Nie potwierdziłem zachowanych pól dokumentu JSON."
 valid=[]
 for r in rows:
  if not isinstance(r,list) or len(r)!=3 or not all(isinstance(v,str) for v in r):continue
  p,k,v=r
  if json_values057.safe_label(p)!=p or not p or k not in ("string","number","boolean","null") or len(v)>160 or any(ord(c)<32 or ord(c)==127 for c in v) or not research_report068.safe(v):continue
  if k=="number" and not re.fullmatch(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?",v) or k=="boolean" and v not in ("true","false") or k=="null" and v!="null":continue
  if q and not matches(p,q):continue
  valid.append(r)
 if not valid:return "Nie potwierdziłem pasującego pola w zachowanym dokumencie JSON. To nie oznacza braku w pełnym pliku. Źródło: "+a["url"]
 out=["Dokument JSON — odczytane pola: "+a["url"]]
 for p,k,v in valid[:8]:out.append(f"[{p}] ({k}) = „{v}”")
 out.append("Zachowane wartości skalarne, dokładne ścieżki JSON Pointer; maksymalnie 64 bezpieczne pola, pokazuję najwyżej osiem. Nie wykonuję zawartości dokumentu.")
 if cap.get("omitted"):out.append("Pominięto pola chronione, zbyt długie lub poza limitem.")
 if q:out.append("Nie pobierałem dokumentu ponownie.")
 return "\n".join(out)
