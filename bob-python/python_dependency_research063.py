"""Combine local Python startup audit and public PyPI reads of fixed known aliases only."""
import re,http.client
import python_startup062 as startup,pypi_info059 as pypi,public_web
from web_search import format_result
BAD="Nie potwierdziłem deklaracji zależności Python. Wybierz folder projektu i istniejący plik startowy .py oraz requirements.txt."
KNOWN={"PIL":"Pillow","yaml":"PyYAML","cv2":"opencv-python","bs4":"beautifulsoup4","sklearn":"scikit-learn"}
def request(t):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz)\s+(?:brakujące|brakujace)\s+biblioteki\s+(?:Python\s+)?dla\s+([A-Za-z0-9_./-]{1,140}\.py)\s+w\s+PyPI[?!]?",t.strip())
 return m[1] if m else None
def lookup(unknown):
 listed=sorted({KNOWN[v] for v in unknown if v in KNOWN},key=str.casefold)
 held=len(set(unknown)-set(KNOWN))
 links=[];tried=0
 for name in listed[:2]:
  tried+=1
  try:
   result=pypi.run(name);rows=result["links"]
   if len(rows)!=1 or rows[0]["url"]!="https://pypi.org/project/"+pypi.check(name)+"/":raise ValueError("metadata")
   links.append(rows[0])
  except public_web.RateLimit:break
  except (OSError,ValueError,TypeError,KeyError,AttributeError,TimeoutError,http.client.HTTPException):continue
 summary=f"Znane brakujące deklaracje: {len(listed)}; potwierdzono w PyPI {len(links)}/{tried}; bez odczytu {len(listed)-tried}; nierozpoznane importy pominięte {held}."
 result={"query":"znane publiczne aliasy zależności Python","provider":"PyPI — metadane publicznego wydania","links":links}
 return summary,result
def handle(chat,entry):
 try:
  detail={};startup.run(chat.s.w,entry,detail)
  if not detail["have"]:return chat.result(BAD)
  summary,result=lookup(detail["unknown"])
  if detail["partial"]:summary+=" Audyt lokalny częściowy."
  answer=summary+"\nTylko stałe, znane mapowania importów; nie wysłałem ścieżek, kodu ani nieznanych nazw. Nie instalowałem, nie zmieniłem deklaracji ani nie potwierdziłem zgodności wersji."
  if result["links"]:answer+="\n"+format_result(result)
  return chat.result(answer,anchor={"kind":"search","query":result["query"],"links":result["links"],"scope":"pypi"} if result["links"] else {"kind":"project_read","project":chat.project_key()})
 except (OSError,ValueError,TypeError,UnicodeError,KeyError):return chat.result(BAD)
