"""Public search plus bounded automatic screening; no cloning or executing code."""
import re,http.client
import public_web,web_search,github_overview061 as ov,research_pair062,research_stop059
from github_issues056 import REPO
HOLD="Podaj publiczny temat bez prywatnych danych, np. „Znajdź gotowe rozwiązanie Godot pathfinding na GitHubie”. Nie wysyłam prywatnego kontekstu."
def request(t):
 m=re.match(r"(?iu)^(?:znajdź|znajdz|poszukaj|wyszukaj)\s+(?:mi\s+)?gotow(?:e|ego)\s+rozwiązani(?:e|a)\s+(.+)\s+na\s+(?:GitHubie|GitHub)[?!]?$",t.strip())
 if not m:m=re.match(r"(?iu)^(?:znajdź|znajdz|poszukaj|wyszukaj)\s+(?:mi\s+)?gotow(?:e|ego)\s+rozwiazani(?:e|a)\s+(.+)\s+na\s+(?:GitHubie|GitHub)[?!]?$",t.strip())
 if not m:return None
 return research_pair062.safe(" ".join(m[1].split())) or ""
def run(q,progress=None):
 if not q:return HOLD,None
 try:result=web_search.specialized("github",q)
 except (OSError,ValueError,TypeError,KeyError,AttributeError,TimeoutError,http.client.HTTPException):return "Nie uzyskałem publicznych kandydatów GitHub. Nie zgaduję.",None
 candidates=[];seen=set()
 for row in result.get("links",[])[:5]:
  try:
   host,path=public_web.validate(row["url"])
   if host!="github.com" or not re.fullmatch("/"+REPO,path) or path.lower() in seen:continue
   seen.add(path.lower());candidates.append(path[1:])
  except (ValueError,TypeError,KeyError):continue
 out=["Wyszukałem gotowe publiczne rozwiązania na GitHubie: "+q+". Sprawdzam maksymalnie dwa pierwsze różne repozytoria, nie instaluję kodu."]
 links=[];verified=0
 for repo in candidates[:2]:
  research_stop059.check()
  if progress:progress("Sprawdzam metadane i README: "+repo)
  try:
   body,a=ov.run((repo,0),None);out.append(body);verified+=1
   links+=a["links"]
  except (OSError,ValueError,TypeError,KeyError,AttributeError,TimeoutError,http.client.HTTPException):
   out.append("Nie potwierdziłem danych repozytorium "+repo+".")
 out.append(f"Potwierdzone metadane: {verified}/{min(2,len(candidates))}; dalsi kandydaci bez oceny: {max(0,len(candidates)-2)}.")
 out.append("To wstępna lista, nie wybór najlepszego rozwiązania. Sprawdź zgodność wersji, treść licencji i wymagania przed użyciem.")
 return "\n\n".join(out),{"kind":"search","scope":"repo_candidates062","query":q,"links":links} if links else None
