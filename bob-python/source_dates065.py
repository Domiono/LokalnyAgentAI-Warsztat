"""Declared publication/update dates from same-page HTML metadata.
Not dates inferred from snippets, HTTP cache headers, URL slugs or device clock.
"""
import re,datetime
from natural_chat import fold
FIELDS={"article:published_time":"published","datepublished":"published","article:modified_time":"updated","datemodified":"updated"}
DATE=re.compile(r"\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2}))?")
def day(raw):
 if not isinstance(raw,str) or not DATE.fullmatch(raw.strip()):return None
 try:
  d=raw.strip()
  if len(d)>10:
   dt=datetime.datetime.fromisoformat(d.replace("Z","+00:00"))
   if abs(dt.utcoffset().total_seconds())>14*3600:return None
  date=datetime.date.fromisoformat(d[:10])
  return date.isoformat() if 1900<=date.year<=2100 else None
 except (ValueError,TypeError,OverflowError):return None
def capture(out,attrs):
 types={FIELDS[x] for name in ("property","name","itemprop") if (x:=(attrs.get(name) or "").lower()) in FIELDS}
 for kind in sorted(types):
  item=out.setdefault(kind,{"days":[],"invalid":False})
  d=day(attrs.get("content")) if len(types)==1 else None
  if d is None or len(item["days"])>=4 and d not in item["days"]:item["invalid"]=True
  elif d not in item["days"]:item["days"].append(d)
def request(text):
 if not isinstance(text,str) or len(text)>120:return None
 t=fold(text).rstrip(" .!?")
 if t in ("pokaz daty zrodel","podaj daty zrodel","sprawdz daty publikacji zrodel","kiedy opublikowano te strone","kiedy zaktualizowano te strone","pokaz daty tej strony"):return 0
 m=re.fullmatch(r"(?:kiedy (?:opublikowano|zaktualizowano)|jaka jest data (?:publikacji|aktualizacji)) (?:zrodlo|zrodla)?\s*s(\d{1,2})",t)
 return int(m[1]) if m and int(m[1])>0 else None
def label(item):
 if not isinstance(item,dict) or not isinstance(item.get("days"),list) or not isinstance(item.get("invalid"),bool):return "brak deklaracji w zapisanym odczycie"
 days=item["days"]
 if len(days)>4 or len(set(str(x) for x in days))!=len(days) or any(not isinstance(d,str) or day(d)!=d for d in days):return "nieprawidłowy zapis"
 if item["invalid"] or len(days)>1:return "niejednoznaczna deklaracja"+(" ("+", ".join(days)+")" if days else "")
 return days[0]+(" (deklaracja strony; JSON-LD)" if item.get("jsonld069") is True else " (deklaracja strony)") if days else "brak deklaracji w zapisanym odczycie"
def answer(a,index):
 from public_web import validate
 from capture_time053 import label as capture_label
 if not isinstance(a,dict):return "Najpierw odczytaj publiczną stronę lub źródła."
 if a.get("kind")=="web":rows=[a] if index in (0,1) else []
 elif a.get("kind")=="research":
  urls=a.get("sources");read=a.get("read_sources")
  if not isinstance(urls,list) or not isinstance(read,list) or len(urls)!=len(read) or len(urls)>9:return "Brakuje zapisanych źródeł."
  if any(not isinstance(r,dict) or u!=r.get("url") for u,r in zip(urls,read)):return "Nie potwierdziłem zapisanych źródeł."
  rows=read
 else:rows=[]
 if index and index>len(rows):return "Nie ma wskazanego odczytanego źródła."
 if not rows:return "Najpierw odczytaj publiczną stronę lub źródła."
 lines=["Daty deklarowane w metadanych odczytanych stron. Nie są niezależnie zweryfikowane i nie oznaczają aktualności treści."]
 for n,row in enumerate(rows,1):
  if index and index!=n:continue
  url=row.get("url")
  try:validate(url)
  except (ValueError,TypeError):return "Nie potwierdziłem zapisanych źródeł."
  dates=row.get("source_dates065")
  if not isinstance(dates,dict):dates={}
  lines.extend([f"[S{n}] {url}","Publikacja: "+label(dates.get("published")),"Aktualizacja: "+label(dates.get("updated")),capture_label(row)])
 lines.append("Nie pobierałem stron ponownie. Nie wnioskuję daty publikacji z daty odczytu.")
 return "\n".join(lines)
