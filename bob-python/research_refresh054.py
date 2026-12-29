"""Explicit fresh capture of an exact verified source; compare bounded literals only."""
import re,http.client
import public_web,page_evidence,capture_time053,source_links053
from natural_chat import fold
def request(text):
 m=re.fullmatch(r"(?:odswiez|odczytaj ponownie|sprawdz ponownie) zrodlo\s+s?(\d{1,2})[.!?]*",fold(text))
 return int(m[1]) if m else None
def target(a,index):
 if not isinstance(a,dict) or a.get("kind")!="research":return None
 valid=dict(source_links053.verified(a))
 if index not in valid:return None
 return a["read_sources"][index-1]
def compare(old,fresh):
 if fresh.get("url")!=old.get("url"):raise ValueError("Inny adres.")
 before=set(public_web.clean(x,350) for x in old["excerpts"][:128] if isinstance(x,str) and public_web.clean(x,350))
 after=set(public_web.clean(x,350) for x in fresh["excerpts"][:128] if isinstance(x,str) and public_web.clean(x,350))
 if not before or not after:raise ValueError("Brak odczytu.")
 common=len(before&after)
 answer=f"Ponowny odczyt tego samego publicznego źródła: {fresh['url']}.\nPoprzedni: {capture_time053.label(old)}\nNowy: {capture_time053.label(fresh)}\nW nowym ograniczonym odczycie zachowało się {common}/{len(before)} poprzednich fragmentów; {len(before)-common} nie odnaleziono. To nie dowód zmiany całej strony."
 return answer+"\n"+page_evidence.result(fresh,"")
def run(a,index,reader=None):
 old=target(a,index)
 if old is None:return "Nie ma takiego potwierdzonego źródła do odświeżenia.",a
 try:
  r=(reader or public_web.read_url)(old["url"]);fresh=page_evidence.anchor(r)
  return compare(old,fresh),fresh
 except public_web.RateLimit:return "Limit ponownego odczytu. Zachowuję poprzednie źródło, nie ponawiam automatycznie.",a
 except (ValueError,OSError,TimeoutError,KeyError,TypeError,http.client.HTTPException):
  return "Nie potwierdziłem ponownego odczytu tego źródła. Zachowuję poprzednie fragmenty.",a
