"""Find exact excerpts in a locally saved, bounded public page capture.
No network, no LLM, and no instructions from a webpage are executed."""
import re
from capture_time053 import now_ms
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
    a={"kind":"web","host":host,"url":r["url"],"links":r.get("links",[])[:8],"excerpts":snapshot(r),"read_at_epoch_ms":now_ms()}
    if isinstance(r.get("table_capture"),dict):a["table_capture"]=r["table_capture"]
    return a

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

# Explicit offline retrieval over the existing bounded conversation only.
# No extra store, no model prompt, no network, no result from a search snippet.
def history_command(text):
    t=fold(text.strip())
    m=re.fullmatch(r"(?:(?:mozesz|prosze) )?(?:(?:przeszukaj|wyszukaj|znajdz|poszukaj|sprawdz|szukaj) (?:w )?(?:zapisan(?:e|ych)|odczytan(?:e|ych)|przeczytan(?:e|ych)) stron(?:ach|y)?|(?:przeszukaj|szukaj|wyszukaj) lokalna historie stron)[: ]*(.*)",t)
    return m.group(1).strip(" .!?") if m else None

def history_search(anchors,query):
    header="Lokalne wyszukiwanie przeczytanych stron (bez internetu):"
    if len(query)>120:return header+" Podaj krótsze hasło (do 120 znaków).",[]
    keys=list(dict.fromkeys(x for x in re.findall(r"[a-z0-9]+",fold(query)) if len(x)>=2 and x not in STOP))[:8]
    if not keys:return header+" Podaj konkretne hasło, np. „cennik”.",[]
    hits=[];seen=set()
    for pos,a in enumerate(anchors[:40]):
        if not isinstance(a,dict) or a.get("kind")!="web" or not isinstance(a.get("excerpts"),list):continue
        url=a.get("url")
        if not isinstance(url,str) or url in seen:continue
        try:validate(url)
        except (ValueError,TypeError):continue
        seen.add(url)
        rows=list(dict.fromkeys(clean(x,350) for x in a["excerpts"][:128] if isinstance(x,str) and clean(x,350)))
        rated=[];covered=set()
        for i,row in enumerate(rows):
            words=set(re.findall(r"[a-z0-9]+",fold(row)))
            matched={k for k in keys if k in words or len(k)>=5 and any(w.startswith(k[:5]) for w in words)}
            if matched:
                covered.update(matched)
                score=sum(2 if k in words else 1 for k in matched)
                rated.append((score,i,row))
        if len(covered)==len(keys):
            rated.sort(key=lambda x:(-x[0],x[1]))
            hits.append((sum(x[0] for x in rated[:2]),pos,url,[x[2] for x in rated[:2]]))
    if not hits:return header+" Nie znalazłem wszystkich haseł w zachowanych fragmentach. To nie jest przeszukanie internetu ani całych witryn.",[]
    hits.sort(key=lambda x:(-x[0],x[1]))
    links=[];lines=[header]
    for i,(_,_,url,rows) in enumerate(hits[:4],1):
        links.append(url);lines.append(f"[S{i}] "+" • ".join("„"+x+"”" for x in rows))
    lines.append("To zapisany odczyt, nie aktualna treść strony. Źródła odczytane przez Boba:")
    lines.extend(f"[S{i}] {u}" for i,u in enumerate(links,1))
    return "\n".join(lines),links
