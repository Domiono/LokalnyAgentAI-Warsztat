"""Public search failure report: only known provider IDs and sanitized reasons."""
import re
import public_web
NAMES={"general":"DuckDuckGo","wiki":"polska Wikipedia","github":"publiczne repozytoria GitHub"}
def reason(e):
    if isinstance(e,ValueError):
        msg=str(e)
        if msg=="Wyszukiwarka wymaga dodatkowego sprawdzenia. Nie omijam go.":return "dodatkowe sprawdzenie (nie omijam)"
        m=re.fullmatch(r"(?:Wyszukiwarka zwróciła|Publiczne źródło zwróciło) HTTP ([1-5][0-9]{2})\.",msg)
        if m:return "HTTP "+m[1]
        if msg in ("Nie znaleziono publicznych wyników w dostępnym formacie.","Brak wyników w tym źródle."):return "brak bezpiecznych wyników"
    return public_web.issue(e)
def entry(provider,e):
    return {"provider":NAMES[provider],"reason":reason(e)}
class Unavailable(ValueError):
    def __init__(self,attempts):
        self.attempts=tuple(attempts[:3])
        self.report="Próby publicznych wyszukiwarek: "+"; ".join(x["provider"]+" — "+x["reason"] for x in self.attempts)+". Nie odczytałem treści żadnego źródła. Spróbuj później lub podaj publiczny adres HTTPS do odczytu."
        super().__init__("Nie uzyskałem wyników ogólnych ani z dostępnych wybranych źródeł publicznych. "+self.report)
