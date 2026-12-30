"""Bounded public research: one search, up to five attempts, three retained sources.
No model/tool execution from page contents; source excerpts are quoted.
"""
import re,time,http.client
import research_checks059
from urllib.parse import urlsplit
import public_web,web_search,page_evidence,docs_discovery,definition_evidence,research_coverage054

STOP=page_evidence.STOP|{"kto","kiedy","gdzie","ile","jakie","jaki","jaka","powiedz","cos","czym","kim","dlaczego","dziala","wynosi","aktualnie","obecnie","najnowsz","informacje"}
def new_topic(text):
    if not isinstance(text,str) or len(text)>300:return False
    return bool(re.match(r"^(?:z innej beczki|zmienmy temat|inne pytanie|nowe pytanie|na inny temat)[ ,:]+",web_search.fold(text)))
def query(text):
    if not isinstance(text,str) or len(text)>300:return None
    t=web_search.fold(text)
    if new_topic(text):t=re.sub(r"^(?:z innej beczki|zmienmy temat|inne pytanie|nowe pytanie|na inny temat)[ ,:]+","",t,count=1)
    # Natural Polish lead-in, not a separate action; only strip known question wrappers.
    t=re.sub(r"^(?:(?:chce|chcialbym|chcialabym) (?:sie dowiedziec|wiedziec)|czy wiesz|czy moglbys mi powiedziec|czy moglabys mi powiedziec|mozesz mi powiedziec)[ ,:]+(?=(?:co to|czym jest|kim jest|jak dziala|dlaczego|kiedy|gdzie|kto|ile|jakie sa|jaka jest|jaki jest|czy)\b)","",t,count=1)
    # Restrict automatic comparisons to public technology topics, never local file paths.
    comparison=bool(re.match(r"^czy\s",t) and re.search(r"\b(?:blender\w*|godot\w*|gltf|glb|python|java|linux|windows|android)\b",t) and re.search(r"\b(?:lepiej|roznic\w*|obsluguj\w*|dziala|wspier\w*|format\w*|czy)\b",t[4:]))
    if re.search(r"\b(?:moj\w*|twoj\w*|nasz\w*|mnie|menedzer|mozesz|potrafisz|umiesz|pamietasz|mam|zrobiles|zrob|napraw|zmien|napisz|wygeneruj|projekt\w*|haslo|password|token|pesel|konto|adres\s+dom\w*)\b",t):return None
    if re.search(r"\bplik\w*\b",t) and not comparison:return None
    if re.search(r"(?:[a-z]:[\\/]|[\\/]|\b(?:lokalnyagentai|bob)\b)",t):return None
    if public_web.domains(text) or re.search(r"\b(?:gdzie mieszka|adres zamieszkania|numer(?:ze|u)? telefonu|numer(?:ze|u)? dowodu|dane osobowe|nr konta)\b",t):return None
    m=re.match(r"^(?:(?:powiedz|opowiedz)(?: mi)? (?:cos )?o|co to(?: jest)?|czym jest|kim jest|jak dziala|dlaczego|kiedy|gdzie|kto|ile(?: kosztuje| wynosi| ma)?|jakie sa|jaka jest|jaki jest)\s+(.+)$",t)
    if comparison:
        # Use only recognized public technical terms; discard unrelated chat.
        canonical={"blender":"Blender","godot":"Godot","gltf":"glTF","glb":"GLB","python":"Python","java":"Java","linux":"Linux","windows":"Windows","android":"Android","tekstur":"texture","material":"material","format":"format","eksport":"export","import":"import"}
        terms=[]
        for mterm in re.finditer(r"\b(?:blender\w*|godot\w*|gltf|glb|python|java|linux|windows|android|tekstur\w*|material\w*|format\w*|eksport\w*|import\w*)\b(?:\s+(\d{1,2}\.\d{1,2}))?",t):
            word=mterm.group(0).split()[0]
            key=next((k for k in canonical if word.startswith(k)),None)
            if key:terms.append(canonical[key]+(" "+mterm.group(1) if mterm.group(1) and key in ("blender","godot","python","java","android") else ""))
        q=" ".join(dict.fromkeys(terms))
    elif m:q=m.group(1).strip(" .!?")
    else:return None
    try:q=web_search.check_query(q)
    except ValueError:return None
    return q

# Short inflection changes only. A shared five-letter prefix is not enough
# evidence, especially for technical identifiers (KeyError vs KeyErase).
_SUFFIXES = {"a","e","i","o","u","y","em","ie","om","ow","ami","ach","iem","ej","ego","ych","ym","s","es"}
_FORMATS = {"glb","gltf"}


def _terms(question):
    return {k for k in re.findall(r"[a-z0-9]+",web_search.fold(question)) if len(k)>=3} - STOP


def _identifier(key):
    return len(key)>5 and key.endswith(("error","exception","warning"))


def _roots(word):
    if len(word)<5 or not word.isalpha() or _identifier(word):
        return ()
    return (word,) + tuple(word[:-n] for n in (1,2,3) if len(word)-n>=5 and word[-n:] in _SUFFIXES)


def _match(row, keys):
    words=set(re.findall(r"[a-z0-9]+",web_search.fold(row)))
    exact=keys & words
    if (keys & _FORMATS and not exact & _FORMATS) or (
            any(map(_identifier,keys)) and not any(map(_identifier,exact))):
        return 0,0,0
    score=sum(6 if k in _FORMATS else 2 for k in exact)
    missing=keys-exact
    similar=0
    if missing:
        initials={k[:5] for k in missing if len(k)>=5}
        roots={r for word in words if word[:5] in initials for r in _roots(word)}
        similar=sum(any(r in roots for r in _roots(k)) for k in missing)
    return score+similar,len(exact),similar


def _reason(question, row, precise):
    if precise:
        return "Tytuł i początek definicji pasują do pytania."
    keys=_terms(question)
    _,exact,similar=_match(row,keys)
    found=exact+similar
    message=("Pasują wszystkie hasła" if found==len(keys) else "Pasuje część haseł")
    message+=f" ({found}/{len(keys)})."
    if similar:
        message+=f" Wynik obejmuje też zbliżone formy słów ({similar})."
    return message


def _rank(rows,question):
    keys=_terms(question)
    if not keys:
        return []
    best, quote=(0,0,0,False),None
    for row in rows[:300]:
        if not isinstance(row,str):
            continue
        score,exact,similar=_match(row,keys)
        priority=(exact+similar,score,exact,len(row)>=45 and len(row.split())>=7)
        if score and priority>best:
            best,quote=priority,row
    return [quote] if quote is not None else []

def _host(url):return (urlsplit(url).hostname or "").removeprefix("www.")
def _ordered(rows):
    # Prioritize different hosts, not assumed independent publishers.
    first=[];repeat=[];hosts=set()
    for row in rows[:5]:
        if not isinstance(row,dict) or not isinstance(row.get("url"),str):continue
        try:public_web.validate(row["url"]);h=_host(row["url"])
        except (ValueError,TypeError):continue
        (repeat if h in hosts else first).append(row);hosts.add(h)
    return first+repeat

def _format_comparison(query,sources):
    keys=set(re.findall(r"[a-z0-9]+",web_search.fold(query)))
    if not {"glb","gltf","texture"}.issubset(keys):return ""
    blender=next(((i,x) for i,x in enumerate(sources,1) if _host(x["url"])=="docs.blender.org"),None)
    godot=next(((i,x) for i,x in enumerate(sources,1) if _host(x["url"])=="docs.godotengine.org"),None)
    if not blender or not godot:return ""
    b=[x.lower() for x in blender[1].get("comparison_evidence",[])]
    g=[x.lower() for x in godot[1].get("comparison_evidence",[])]
    packed=any(".glb" in x and "single" in x and "texture" in x and "file" in x for x in b)
    separate=any(".gltf" in x and ".bin" in x and "texture" in x for x in b)
    supported=any("gltf" in x and "texture" in x and "separately" in x for x in g)
    if not (packed and separate and supported):return ""
    return (f"Jeśli chcesz łatwo przenieść model razem z teksturami, wybrałbym GLB. Pakuje obsługiwane tekstury i siatkę w jeden plik [S{blender[0]}]. "
            f"Oddzielny glTF jest wygodny, gdy chcesz osobno edytować tekstury; wymaga zachowania plików obok siebie [S{blender[0]}]. "
            f"Godot obsługuje eksport tekstur wraz z modelem i osobno [S{godot[0]}]. Nie oznacza to gwarancji przeniesienia wszystkich materiałów.\n")
def run(question,q,search=None,reader=None,progress=None,preview=None,exclude=None):
    progress=progress or (lambda text:None)
    preview=preview or (lambda event:None)
    if search is None:
        def search(q):
            if docs_discovery.selected_roots(q):
                try:return docs_discovery.search(q)
                except (ValueError,OSError,TimeoutError,http.client.HTTPException):pass
            return web_search.search(q)
    reader=reader or public_web.read_url
    q=web_search.check_query(q)
    progress("Szukam publicznych informacji…")
    try:result=search(q)
    except (ValueError,OSError,TimeoutError,http.client.HTTPException):
        return "Nie udało mi się uzyskać wyników z dostępnych publicznych wyszukiwarek. Nie będę zgadywać.",[],[]
    provider=str(result.get("provider","Publiczne wyniki"))[:180];rows=result.get("links",[])
    site=result.get("site_host")
    if site:
        import site_research055
        rows=[r for r in rows[:5] if isinstance(r,dict) and site_research055.matches(r.get("url"),site)]
    official=result.get("scope")=="official_docs"
    seen=set();actual=set();blocked_hosts=set();sources=[];lines=[];definition=None;attempts=0;deadline=time.monotonic()+55
    # Resource identity ignores only the spelling of an HTTPS authority
    # (host case, explicit default port) and an empty root path. Preserve the
    # original URL in source links and never merge distinct case-sensitive paths.
    for previous in exclude or ():
        try:
            actual.add(public_web.validate(previous))
        except (ValueError,TypeError):
            continue
    ordered=[]
    for row in _ordered(rows):
        key=public_web.validate(row["url"])
        if key in actual or key in seen:
            continue
        seen.add(key)
        ordered.append((row["url"],key))
    if actual and not ordered:return "Nie znalazłem nowych adresów w dostępnych wynikach. Nie pobierałem ponownie znanych stron.",[],[]
    candidates=len(ordered);limited=failed=irrelevant=duplicate=0
    wanted_hosts={_host(url) for url,_ in ordered} if official else set()
    quotes=[]
    # Search result summaries are not used as evidence.
    for url,key in ordered:
        if attempts>=5 or len(sources)>=3 or time.monotonic()>deadline:break
        if official and wanted_hosts and wanted_hosts.issubset({_host(a["url"]) for a in sources}):break
        if _host(url) in blocked_hosts:continue
        if key in actual:
            progress("Pomijam odczytany adres w "+_host(url))
            continue
        attempts+=1
        progress("Otwieram: "+_host(url))
        try:
            page=reader(url);a=page_evidence.anchor(page)
        except public_web.RateLimit:
            limited+=1;blocked_hosts.add(_host(url));progress("Limit odczytów: "+_host(url));continue
        except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError):
            failed+=1;progress("Nie udało się odczytać: "+_host(url));continue
        if _host(a["url"])!=_host(url) or (site and not site_research055.matches(a["url"],site)):
            failed+=1
            progress("Pomijam stronę spoza zakresu badania.")
            continue
        final=public_web.validate(a["url"])
        if final in actual:
            duplicate+=1
            progress("Przekierowanie do odczytanej strony w "+_host(a["url"]))
            continue
        actual.add(final)
        body=page.get("evidence") or page.get("paragraphs",[])
        # Give substantive body paragraphs priority; do not treat a page title as proof.
        body=[x for x in body if x!=page.get("title") and x not in page.get("headings",[]) and len(x.split())>=4 and len(x)>=30]
        excerpts=_rank(body,q)
        precise=definition_evidence.select(question,page.get('title',''),body)
        if precise:excerpts=[precise]
        # Attempt count and retained source numbers are distinct. An unrelated
        # page must not be mistaken for an excerpt used in the answer.
        title=public_web.clean(page.get("title",""),180) or "Odczytana strona"
        prefix=f"Próba {attempts}/{candidates} · "
        if not excerpts:
            reason="Brak pasującego tekstu" if body else "Brak tekstu do porównania"
            preview({"url":a["url"],"title":title,"text":prefix+"pominięto. "+reason+"."})
            irrelevant+=1
            progress(reason+": "+_host(a["url"]))
            continue
        preview({"url":a["url"],"title":title,
                 "text":prefix+f"źródło [S{len(sources)+1}]\n"+_reason(q,excerpts[0],precise)
                        +"\n"+public_web.clean(excerpts[0],350)})
        # Only the actual body captures can trigger the narrow format comparison.
        if official and {"glb","gltf","texture"}.issubset(set(re.findall(r"[a-z0-9]+",web_search.fold(q)))):
            comparison=[x for x in body if ("texture" in x.lower() and any(k in x.lower() for k in (".glb",".gltf","separately")))]
            a["comparison_evidence"]=comparison[:12]
        # Keep bounded literal evidence from this confirmed source.
        a["excerpts"]=a["excerpts"][:32] if all(x in a["excerpts"][:32] for x in excerpts) else list(dict.fromkeys(excerpts+a["excerpts"][:30]))
        progress("Odczytano: "+_host(a["url"]))
        sources.append(a)
        quotes.append(excerpts[0])
        if precise and definition is None:definition=(len(sources),precise)
        lines.append(f"[S{len(sources)}] "+" • ".join("„"+x+"”" for x in excerpts))
    coverage=research_coverage054.summary(candidates,attempts,len(sources),limited,failed,irrelevant,duplicate)
    if not sources:
        return "Wyniki wyszukiwania: "+provider+". Nie znalazłem pasującego tekstu w rzeczywiście otwartych stronach. Nie potwierdzam odpowiedzi."+(("\n"+coverage.strip()) if coverage else ""),[],[]
    links=[a["url"] for a in sources]
    text="Sprawdziłem publiczne strony ("+str(len(sources))+" ze znalezionych wyników).\nZakres: "+provider+".\n"
    hosts={_host(u) for u in links}
    if len(hosts)==1:text+="Jedna witryna — bez niezależnego porównania.\n"
    else:text+="Odczytane różne domeny: "+str(len(hosts))+". Niezależność wydawców niepotwierdzona.\n"
    text+=coverage
    text+=research_checks059.summary(quotes)
    comparison=_format_comparison(q,sources) if official else ""
    if comparison:text+=comparison
    for a in sources:
        matched=a.pop("comparison_evidence",[])
        if comparison and matched:a["excerpts"]=list(dict.fromkeys(matched+a["excerpts"]))[:32]
    if not comparison and definition:text+=f"Krótka definicja z odczytanej strony [S{definition[0]}]: „{definition[1]}”\n"
    elif not comparison:text+="Znalezione fragmenty, nie pełne potwierdzenie:\n"+"\n".join(lines)
    else:text+="\nŹródła i odczytane fragmenty są dostępne poniżej."
    text+="\nŹródła odczytane przez Boba:\n"+"\n".join(f"[S{i}] {u}" for i,u in enumerate(links,1))
    return text,links,sources
