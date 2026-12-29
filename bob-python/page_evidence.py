"""Find exact excerpts in a locally saved, bounded public page capture.
No network, no LLM, and no instructions from a webpage are executed."""
import re
from public_web import fold, validate, clean

MARKER="Poprzednia odpowiedź zawierała dane ze źródła publicznego. Nie przekazuję ich modelowi. Aby sprawdzić treść, użyj wyszukiwania na odczytanej stronie."
STOP={"co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj"}
def command(text):
    t=fold(text.strip()).rstrip(" .!?")
    if t in ("pokaz wiecej tresci","pokaz cala odczytana tresc","pokaz fragmenty strony","pokaz wiecej ze strony"):
        return ""
    m=re.fullmatch(r"(?:(?:mozesz|prosze) )?(?:(?:znajdz|wyszukaj|poszukaj|sprawdz) na tej stronie|co (?:na tej stronie|ta strona) (?:napisano|mowi|podaje) o)\s+(.+)",t)
    return m.group(1).strip() if m else None

def snapshot(r):
    parts=[r.get("title",""),r.get("description","")]+(r.get("evidence") or r.get("headings",[])+r.get("paragraphs",[]))
    return list(dict.fromkeys(clean(x,350) for x in parts if isinstance(x,str) and clean(x,350)))[:128]

def anchor(r):
    host,_=validate(r["url"])
    return {"kind":"web","host":host,"url":r["url"],"links":r.get("links",[])[:8],"excerpts":snapshot(r)}

def result(saved,query):
    if not isinstance(saved,dict) or saved.get("kind")!="web" or not saved.get("url") or not isinstance(saved.get("excerpts"),list):
        return "Najpierw odczytaj publiczną stronę. Potem napisz np. „znajdź na tej stronie cennik”."
    url=saved["url"];validate(url)
    rows=list(dict.fromkeys(clean(x,350) for x in saved["excerpts"][:128] if isinstance(x,str) and clean(x,350)))
    if not rows:return "Nie ma zapisanych fragmentów tej strony. Odczytaj ją ponownie."
    if query:
        if len(query)>120:return "Podaj krótsze hasło do znalezienia na tej stronie."
        keys=list(dict.fromkeys(x for x in re.findall(r"[a-z0-9]+",fold(query)) if len(x)>=2 and x not in STOP))[:8]
        if not keys:return "Podaj konkretne hasło, np. „cennik” lub „godziny otwarcia”."
        scored=[]
        for i,row in enumerate(rows):
            words=re.findall(r"[a-z0-9]+",fold(row))
            # Conservative inflection matching; never infer or paraphrase.
            n=sum(any(w==k or len(k)>=5 and w.startswith(k[:5]) for w in words) for k in keys)
            if n:scored.append((n,i,row))
        if not scored:return "Nie znalazłem pasującego fragmentu w zapisanym odczycie strony. To nie znaczy, że informacji nie ma na całej witrynie.\nŹródło: "+url
        rows=[x[2] for x in sorted(scored,key=lambda x:(-x[0],x[1]))[:4]]
    else:rows=rows[:8]
    return "Fragmenty zapisanego odczytu (cytaty ze strony, nie nowe wyszukiwanie):\n"+"\n".join("• „"+r+"”" for r in rows)+"\nŹródło: "+url
