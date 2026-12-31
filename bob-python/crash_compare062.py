"""Local comparison of recognized crash-log markers, not crash counts or root cause."""
import re
from program_adapters import safe_path
from scene_summary053 import printable
BAD="Wybierz dwa różne pliki .log lub .txt z folderu projektu, maks. 2 MiB każdy. Nie odczytuję ścieżek spoza projektu."
PATH=r"([A-Za-z0-9_./-]{1,140}\.(?:log|txt))"
PAT=re.compile(r"(?iu)(?:porównaj|porownaj|zestaw)\s+(?:awarie|błędy|bledy)\s+w\s+logach\s+"+PATH+r"\s+(?:i|oraz|z)\s+"+PATH+r"[?!]?")
RULES=[
 ("Pamięć (OOM)",r"\b(?:OutOfMemoryError|std::bad_alloc|VK_ERROR_OUT_OF_DEVICE_MEMORY|GL_OUT_OF_MEMORY|out of memory|failed to allocate memory)\b","Sprawdź szczytowe użycie pamięci i wczytywane zasoby."),
 ("Błąd natywny",r"\b(?:SIGSEGV|SIGABRT|SIGBUS|SEGV_MAPERR|SEGV_ACCERR)\b","Potrzebny jest pełny stos z symbolami dla dokładnego wydania."),
 ("Utrata urządzenia graficznego",r"\b(?:VK_ERROR_DEVICE_LOST|GL_CONTEXT_LOST|EGL_CONTEXT_LOST)\b","Sprawdź wersję sterownika, renderer i scenę reprodukcji."),
 ("Błąd parsowania lub kompilacji",r"\b(?:Parse Error|Parser Error|SyntaxError|Compilation failed|Shader compilation failed)\b","Sprawdź wskazany plik i wiersz w tej samej wersji."),
 ("Brak zasobu",r"\b(?:Failed loading resource|Cannot open resource|Resource not found|FileNotFoundException|FileNotFoundError)\b","Sprawdź rzeczywiste ścieżki w tym samym wydaniu."),
 ("Brak odpowiedzi (ANR)",r"\b(?:ANR in|Application Not Responding|Input dispatching timed out)\b","Sprawdź blokowanie głównego wątku i czas klatki."),
]
def request(t):
 m=PAT.fullmatch(t.strip())
 if not m:return None
 a,b=m.groups()
 return (a,b) if a.casefold()!=b.casefold() and all(printable("res://"+v) for v in (a,b)) else ()
def read(root,p):
 with safe_path(root,p,{".log",".txt"}).open("rb") as f:raw=f.read(2*1024*1024+1)
 if len(raw)>2*1024*1024 or b"\0" in raw:raise ValueError(BAD)
 return raw.decode("utf-8-sig")
def scan(s):
 if "-----BEGIN " in s and "PRIVATE KEY-----" in s:raise ValueError(BAD)
 rows=s.splitlines();matches=[]
 if len(rows)>100000:raise ValueError(BAD)
 for _,pattern,_ in RULES:
  count=0;first=[]
  for i,line in enumerate(rows,1):
   if re.search(pattern,line,re.I):
    count+=1
    if len(first)<3:first.append(i)
  matches.append((count,first))
 return len(rows),matches
def report(a,b):
 na,aa=scan(a);nb,bb=scan(b)
 out=[f"Porównanie markerów awarii: pierwszy log {na} wierszy, drugi {nb} wierszy."]
 for (label,_,hint),(ca,la),(cb,lb) in zip(RULES,aa,bb):
  if not (ca or cb):continue
  out.append(f"• {label}: {ca} → {cb} (zmiana {cb-ca:+d}); wiersze pierwszego: {', '.join(map(str,la)) or '—'}; drugiego: {', '.join(map(str,lb)) or '—'}.")
  if cb:out.append("  "+hint)
 if not any(x[0] for x in aa+bb):out.append("Nie rozpoznałem obsługiwanych markerów.")
 out.append("To liczba wierszy z markerami, nie liczba awarii. Logi mogą mieć różny zakres i powtórzenia; brak markera nie dowodzi naprawy. Nie pokazuję surowych danych ani nie zmieniam plików.")
 return "\n".join(out)
def run(w,a,b):return report(read(w.root,a),read(w.root,b))

def run_evidence(w,a,b):
 first,second=read(w.root,a),read(w.root,b)
 answer=report(first,second)
 return answer,[i for i,(count,_) in enumerate(scan(second)[1]) if count]
