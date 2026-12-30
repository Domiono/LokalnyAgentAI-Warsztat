"""Find an exact user-provided UI/error phrase, open and navigate verified source locations."""
import re,hashlib
from natural_chat import fold
from project_read import scrub,render
from project_context059 import _revision
from project_audit052 import safe_label
from web_search import check_query
BAD="Podaj zwykły fragment komunikatu z projektu (2–120 znaków), bez haseł, tokenów i prywatnych identyfikatorów."
MISSING="Najpierw znajdź komunikat w wybranym projekcie. Np. „Znajdź komunikat błędu Brak pliku w projekcie”."
CHANGED="Plik zmienił się od wyszukiwania. Znajdź komunikat ponownie."
def request(text):
 m=re.fullmatch(r'(?iu)(?:(?:bob[,:]?|proszę|prosze)\s+)*(?:czy\s+)?(?:(?:możesz|mozesz)\s+(?:mi\s+)?)?(?:znajdź|znajdz|odszukaj|zlokalizuj|znaleźć|znalezc)\s+(?:mi\s+)?(?:komunikat(?:\s+błędu|\s+bledu)?|tekst)\s+(.+?)\s+w\s+projekcie[?!]?',text.strip())
 if not m:return None
 q=m[1].strip()
 for a,b in (('"','"'),('„','”'),('“','”'),("'","'")):
  if q.startswith(a) and q.endswith(b):q=q[1:-1].strip();break
 return q
def selection(text):
 m=re.fullmatch(r'(?iu)(?:pokaż|pokaz|otwórz|otworz|odczytaj)\s+(?:miejsce|wynik z projektu|wynik kodu)\s+(?:nr\.?\s*)?([0-9]{1,2})[?!]?',text.strip())
 if m:return int(m[1])
 m=re.fullmatch(r'(?iu)(?:pokaż|pokaz|otwórz|otworz|odczytaj)\s+(pierwszy|drugi|trzeci|czwarty|piąty|piaty)\s+(?:wynik z projektu|wynik kodu)[?!]?',text.strip())
 if m:return {"pierwszy":1,"drugi":2,"trzeci":3,"czwarty":4,"piaty":5}[fold(m[1])]
 return None
def find(w,project,q):
 try:
  if not 2<=len(q)<=120 or scrub(q)!=q or check_query(q)!=q or any(ord(c)<32 for c in q):raise ValueError()
 except (ValueError,TypeError):return BAD,None
 data=w.search(q,with_locations=True);rows=[]
 for item in data["matches"]:
  if type(item.get("line")) is not int or not re.fullmatch(r"[a-f0-9]{64}",item.get("sha","")):continue
  rows.append({"path":item["path"],"line":item["line"],"sha":item["sha"]})
 rows.sort(key=lambda item:(item["path"],item["line"]));total=len(rows);rows=rows[:12]
 out=[f"Znalezione miejsca komunikatu w kodzie: {total}. Sprawdzone pliki: {data['scanned']}. To dosłowne dopasowania tekstu, nie diagnoza przyczyny."]
 for i,item in enumerate(rows,1):out.append(f"• {i}. {safe_label(item['path'])}:{item['line']}")
 if data["truncated"] or data["skipped"] or total>12:out.append("Wyszukiwanie ograniczone; nie sprawdzono całego projektu.")
 if rows:out.append("Napisz np. „Pokaż miejsce 1”, aby odczytać otaczające wiersze z tej wersji pliku.")
 return "\n".join(out),{"kind":"project_read","scope":"error_locations060","project":project,"locations":rows} if rows else None
def show(w,project,a,index):
 if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("scope")!="error_locations060" or a.get("project")!=project or not isinstance(a.get("locations"),list):return MISSING,None
 rows=a["locations"]
 if not 1<=index<=min(12,len(rows)):return "Nie ma takiego miejsca na liście.",a
 try:
  row=rows[index-1];path=row["path"];line=row["line"];p=w.path(path)
  with p.open("rb") as f:raw=f.read(80001)
  if len(raw)>80000 or hashlib.sha256(raw).hexdigest()!=row["sha"]:return CHANGED,None
  text=raw.decode("utf-8");lines=re.split(r"\r\n|\r|\n",text)
  if type(line)is not int or not 1<=line<=len(lines) or scrub(lines[line-1])!=lines[line-1]:raise ValueError()
  start=max(1,line-3);end=line+4
  output,first,last,total=render(path,text,start,end)
  if not first or not first<=line<=last:raise ValueError()
  anchor={"kind":"project_read","scope":"local_text059","project":project,"path":path,"first":first,"last":last,"width":end-start+1,"total":total,"revision":_revision(project,path,raw),"error_line060":line,"error_sha060":row["sha"]}
  return f"Wybrane miejsce {index}, wiersz komunikatu {line}.\n"+output,anchor
 except (KeyError,TypeError,ValueError,OSError,UnicodeError):return CHANGED,None
