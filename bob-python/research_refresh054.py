"""Explicit fresh capture of an exact verified source; compare bounded literals only."""
import re,http.client
import public_web,page_evidence,capture_time053,source_links053,research_stop059
from natural_chat import fold
def request(text):
 m=re.fullmatch(r"(?:odswiez|odczytaj ponownie|sprawdz ponownie) zrodlo\s+s?(\d{1,2})[.!?]*",fold(text))
 return int(m[1]) if m else None
def batch_request(text):
    """Same explicit refresh verbs, exact bounded numbered source selection.
    Empty tuple owns malformed plural commands: never pass mixed scope to a model.
    """
    if not isinstance(text,str):return None
    t=fold(text).strip().rstrip(" .!?")
    if not re.match(r"^(?:odswiez|odczytaj ponownie|sprawdz ponownie) zrodla(?=\s|$)",t):return None
    if len(text)>350 or any(ord(c)<32 for c in text):return ()
    h=re.fullmatch(r"(?:odswiez|odczytaj ponownie|sprawdz ponownie) zrodla(?:\s+(.*))?",t)
    if not h:return ()
    body=h[1] or ""
    if not re.fullmatch(r"s[1-9](?:(?:, ?| (?:i|oraz) )s[1-9]){1,2}",body):return ()
    return tuple(int(x) for x in re.findall(r"s([1-9])",body))

BATCH_HOLD="Nie potwierdziłem pełnego odświeżenia wskazanego zestawu. Zachowuję poprzednie odczyty; nie łączę częściowo odświeżonych danych."
BATCH_SCOPE="Wskaż dwa lub trzy różne numery odczytanych źródeł z bieżącego zestawienia. Nie szukam nowych adresów."
def run_batch(a,indexes,reader=None,progress=None,preview=None):
    """All selected exact URLs are verified and staged, then publish once."""
    import research_audit059,research_refine061,research_more054,source_dates065
    from turn_ceiling071 import permits,Effect,MESSAGE
    keep=a if _set_enabled(a) and research_audit059._sources(a) else None
    if not permits(Effect.PUBLIC_READ):return MESSAGE,keep
    if type(indexes) is not tuple or not 2<=len(indexes)<=3 or any(type(i) is not int for i in indexes) or len(set(indexes))!=len(indexes) or not keep:return BATCH_SCOPE,keep
    q=research_refine061.safe(a.get("research_query"))
    if not q or not 1<=len(page_evidence.local_keys(q))<=page_evidence.MAX_QUERY_TERMS or not research_more054.saved(a):return BATCH_SCOPE,keep
    old=[]
    for i in indexes:
        if type(i) is not int:return BATCH_SCOPE,keep
        row=target(a,i)
        if not row or not research_audit059.quoted(row):return BATCH_SCOPE,keep
        old.append(row)
    if len({r.get("url") for r in old})!=len(old):return BATCH_SCOPE,keep
    research_stop059.begin();working=a
    try:
        # Validate all selections first; no fallback search, no replacement URL.
        for n,(i,row) in enumerate(zip(indexes,old),1):
            research_stop059.check()
            if progress:progress(f"Odczytuję wybrane źródło S{i} ({n}/{len(indexes)})…")
            page=(reader or public_web.read_url)(row["url"])
            research_stop059.check()
            if page.get("url")!=row["url"]:return BATCH_HOLD,a
            fresh=page_evidence.anchor(page)
            _,staged=_replace_set(working,i,page,fresh)
            if staged is working:return BATCH_HOLD,a
            working=staged
        research_stop059.check()
        if working["sources"]!=a["sources"] or any(working["read_sources"][i-1]!=a["read_sources"][i-1] for i in range(1,len(a["sources"])+1) if i not in indexes):return BATCH_HOLD,a
        sources=research_audit059._sources(working)
        if not sources or any(not research_audit059.quoted(working["read_sources"][i-1]) for i in indexes):return BATCH_HOLD,a
        out=["Odświeżyłem wszystkie wybrane źródła: "+", ".join(f"[S{i}]" for i in indexes)+". Porównuję tylko te odczyty. Numery i adresy bez zmian."]
        for i,row in enumerate(working["read_sources"],1):
            dates=row.get("source_dates065");dates=dates if isinstance(dates,dict) else {}
            out.extend([f"[S{i}] {row['url']} — "+("ponowny odczyt" if i in indexes else "wcześniejszy odczyt, nie pobierano ponownie"),capture_time053.label(row),"Publikacja deklarowana: "+source_dates065.label(dates.get("published")),"Aktualizacja deklarowana: "+source_dates065.label(dates.get("updated"))])
        for x,i in enumerate(indexes):
            for j in indexes[x+1:]:out.append(research_audit059._compare_pair(sources,(i,j)))
        out.append("Daty są deklaracjami stron, a czas odczytu nie potwierdza aktualności ani prawdziwości. Nie szukałem nowych adresów.")
        if len("\n".join(out))>12000:return BATCH_HOLD,a
        if preview:
            for i in indexes:
                r=working["read_sources"][i-1]
                preview({"url":r["url"],"title":f"Ponowny odczyt S{i}","text":"\n".join(research_audit059.quoted(r))})
        return "\n".join(out),working
    except (ValueError,OSError,TimeoutError,KeyError,TypeError,http.client.HTTPException):
        research_stop059.check()
        return BATCH_HOLD,a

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


# Current ordinary multi-source research: update exactly one observed source.
# Old single-source or specialized capture semantics remain unchanged.
def _set_enabled(a):
    return isinstance(a,dict) and (a.get("goal_public068") is not None or a.get("refresh_set069") is True) and isinstance(a.get("sources"),list) and 2<=len(a["sources"])<=3 and not any(k in a for k in ("research_direct","research_site","research_bundle","verification_claim066"))

def _replace_set(a,index,page,fresh):
    import research_audit059,research_refine061,research_numbers066,research_more054,research_synthesis068
    q=research_refine061.safe(a.get("research_query"))
    if not q or not research_audit059._sources(a):return _failed(a,"niezweryfikowane zestawienie")
    keys=page_evidence.local_keys(q)
    if not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return _failed(a,"niepoprawny zakres pytania")
    body=list(dict.fromkeys(v for v in page.get("evidence",[]) if isinstance(v,str) and 30<=len(v)<=350 and v!=page.get("title") and v not in page.get("headings",[])))
    matches=[v for terms,_,v in page_evidence.matches(body,keys) if terms==keys and research_numbers066.permits(v,research_numbers066.constraints(q))][:2]
    if not matches:return "Nie potwierdziłem pełnego pasującego tekstu w nowym odczycie. Zachowuję wcześniejsze cytaty i numery źródeł.",a
    rows=list(a["read_sources"]);prior=rows[index-1]
    fresh["excerpts"]=list(dict.fromkeys(matches+body))[:32]
    fresh["citation_indexes"]=list(range(len(matches)))
    fresh["body_indexes"]=list(range(len(fresh["excerpts"])))
    rows[index-1]=fresh
    saved=research_more054.saved(a)
    if not saved:return _failed(a,"niezweryfikowany zakres")
    _,rounds,seen=saved
    # Rebuild the saved index from actual current rows, never retain an old
    # copy of the refreshed source or a cached verdict about the earlier set.
    other=[r for r in a.get("research_all",[]) if isinstance(r,dict) and r.get("url") not in a["sources"]]
    kept=research_more054.anchor(q,list(a["sources"]),rows,seen,rounds,other)
    kept["refresh_set069"]=True
    data,_,report=research_synthesis068.assess(kept,q)
    kept[research_synthesis068.KEY]=data
    answer=f"Ponowny odczyt tego samego publicznego źródła [S{index}]: {fresh['url']}.\nPoprzedni: {capture_time053.label(prior)}\nNowy: {capture_time053.label(fresh)}\nZachowuję numery źródeł i ponownie porównuję zachowane cytaty. Pozostałe źródła nie zostały ponownie pobrane.\n"+"\n".join("• „"+v+"”" for v in matches)
    return answer+"\n"+report,kept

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
        if _set_enabled(a):return _replace_set(a,index,page,fresh)
        return compare(old, fresh), fresh
    except public_web.RateLimit:
        return "Limit ponownego odczytu. Zachowuję poprzednie źródło, nie ponawiam automatycznie.", a
    except (ValueError, OSError, TimeoutError, KeyError, TypeError, http.client.HTTPException) as unavailable:
        research_stop059.check()
        return _failed(a, public_web.issue(unavailable))
