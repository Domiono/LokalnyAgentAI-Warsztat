"""Choose a visible saved link by its label, never guess or broaden search."""
import re
from public_web import fold,validate,clean,selection
def request(text):
 if selection(text) is not None:return None
 m=re.fullmatch(r"(?:teraz )?(?:otworz|przeczytaj|odczytaj|wejdz w) (?:link|odnośnik|odnosnik|pozycje o nazwie)\s+(.{1,100})",fold(text.strip()).rstrip(" .!?"))
 return m.group(1).strip(' "„”') if m else None
def words(t):
 return re.findall(r"[a-z0-9]+",fold(t))
def choose(a,query):
 if not isinstance(a,dict) or a.get("kind") not in ("web","search") or not isinstance(a.get("links"),list):
  return None,"Najpierw odczytaj publiczną stronę lub wyszukaj publiczne wyniki."
 keys=words(query)
 if not keys:return None,"Podaj nazwę linku z zapisanej listy."
 candidates=[];exact=[]
 for i,link in enumerate(a["links"][:8],1):
  if not isinstance(link,dict) or not isinstance(link.get("label"),str):continue
  label=clean(link["label"],100)
  try:
   u=link["url"];host,_=validate(u)
   if a["kind"]=="web":
    source_host,_=validate(a["url"])
    if host.removeprefix("www.")!=source_host.removeprefix("www."):continue
  except (ValueError,TypeError,KeyError):continue
  parts=words(label)
  if not parts:continue
  if parts==keys:exact.append((i,label,u))
  elif all(k in parts for k in keys):candidates.append((i,label,u))
 matches=exact or candidates
 if len(matches)==1:return matches[0][2],None
 if matches:return None,"Znalazłem kilka pasujących linków. Nie otwieram żadnego bez wyboru:\n"+"\n".join(f"{i}. {label}" for i,label,_ in matches)+"\nNapisz „Otwórz link” i jego numer."
 return None,"Nie znalazłem nazwy linku w zapisanej liście. Nie wyszukiwałem innych stron."
