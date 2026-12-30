"""Explicit fresh capture of an exact verified source; compare bounded literals only."""
import re,http.client
import public_web,page_evidence,capture_time053,source_links053,research_stop059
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
def _failed(a, reason):
    return (f"Nie potwierdziłem ponownego odczytu tego źródła ({reason}). "
            "Zachowuję poprzednie fragmenty.", a)


def run(a, index, reader=None):
    old = target(a, index)
    if old is None:
        return "Nie ma takiego potwierdzonego źródła do odświeżenia.", a
    research_stop059.begin()
    try:
        page = (reader or public_web.read_url)(old["url"])
        research_stop059.check()
        fresh = page_evidence.anchor(page)
        body = page.get("evidence") or page.get("paragraphs", [])
        if not any(isinstance(row, str) and row != page.get("title") and row not in page.get("headings", [])
                   and len(row) >= 30 and len(row.split()) >= 4 for row in body):
            return _failed(a, "brak dostępnego tekstu")
        if old["url"] != page["url"]:
            return _failed(a, "zmiana adresu strony")
        return compare(old, fresh), fresh
    except public_web.RateLimit:
        return "Limit ponownego odczytu. Zachowuję poprzednie źródło, nie ponawiam automatycznie.", a
    except (ValueError, OSError, TimeoutError, KeyError, TypeError, http.client.HTTPException) as unavailable:
        research_stop059.check()
        return _failed(a, public_web.issue(unavailable))
