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
# Exact str.splitlines separators (including Python's three extra control
# separators), CRLF is one boundary. Every boundary is nonword for our rules.
_LINE_BREAK=re.compile(r"\r\n|[\n\r\v\f\x1c-\x1e\x85\u2028\u2029]")
_PATTERNS=[re.compile(pattern,re.I) for _,pattern,_ in RULES]
def scan(s):
 if "-----BEGIN " in s and "PRIVATE KEY-----" in s:raise ValueError(BAD)
 counts=[0]*len(RULES);first=[[] for _ in RULES];rows=0
 def line(start,end):
  nonlocal rows
  rows+=1
  if rows>100000:raise ValueError(BAD)
  # No copied line string: all rules have word boundaries and line delimiters
  # are nonword, so search(...,start,end) is equivalent to isolated lines.
  for j,pat in enumerate(_PATTERNS):
   if pat.search(s,start,end):
    counts[j]+=1
    if len(first[j])<3:first[j].append(rows)
 start=0
 for boundary in _LINE_BREAK.finditer(s):
  line(start,boundary.start());start=boundary.end()
 if start<len(s):line(start,len(s))
 return rows,list(zip(counts,first))
def report(a,b):return report_scans(scan(a),scan(b))
def report_scans(first,second):
 na,aa=first;nb,bb=second
 out=[f"Porównanie markerów awarii: pierwszy log {na} wierszy, drugi {nb} wierszy."]
 for (label,_,hint),(ca,la),(cb,lb) in zip(RULES,aa,bb):
  if not (ca or cb):continue
  out.append(f"• {label}: {ca} → {cb} (zmiana {cb-ca:+d}); wiersze pierwszego: {', '.join(map(str,la)) or '—'}; drugiego: {', '.join(map(str,lb)) or '—'}.")
  if cb:out.append("  "+hint)
 if not any(x[0] for x in aa+bb):out.append("Nie rozpoznałem obsługiwanych markerów.")
 out.append("To liczba wierszy z markerami, nie liczba awarii. Logi mogą mieć różny zakres i powtórzenia; brak markera nie dowodzi naprawy. Nie pokazuję surowych danych ani nie zmieniam plików.")
 return "\n".join(out)
def run(w,a,b):
 first=scan(read(w.root,a));second=scan(read(w.root,b))
 return report_scans(first,second)

def run_evidence(w,a,b):
 # One scan per file, category evidence comes from the same parsed second log.
 first=scan(read(w.root,a));second=scan(read(w.root,b))
 return report_scans(first,second),[i for i,(count,_) in enumerate(second[1]) if count]
