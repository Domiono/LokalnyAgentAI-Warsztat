"""Generate a local source manifest from current saved research; no new fetch."""
import re
from natural_chat import fold
from research_bundle054 import saved_rows
from capture_time053 import label

def requested(text):
 return bool(re.fullmatch(r"(?:zapisz|eksportuj|pobierz) (?:raport z researchu|raport z wyszukiwania|liste zrodel|zrodla do pliku)[.!?]*",fold(text)))

def report(a):
 if isinstance(a,dict) and "verification_claim066" in a:
  import research_conflicts066
  return research_conflicts066.saved_report(a)
 if not isinstance(a,dict) or a.get("kind")!="research" or not isinstance(a.get("research_query"),str):return None
 rows=saved_rows(a.get("research_all",[]),a["research_query"])
 if not rows:return None
 lines=["Bob AI — źródła zapisanego researchu",f"Liczba potwierdzonych odczytów: {len(rows)}","Zapis lokalny, bez ponownego pobierania i bez oceny aktualności."]
 for i,row in enumerate(rows,1):lines.extend(["",f"[S{i}] {row['url']}",label(row)])
 return "\n".join(lines)+"\n"
