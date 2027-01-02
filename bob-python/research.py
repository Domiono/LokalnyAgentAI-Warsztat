"""Bounded public research: one search, up to five attempts, three retained sources.
No model/tool execution from page contents; source excerpts are quoted.
"""
import re,time,http.client
import research_checks059, format_support059, research_stop059, web_terms059
from urllib.parse import urlsplit
import public_web,web_search,page_evidence,docs_discovery,definition_evidence,research_coverage054

STOP=page_evidence.STOP|{"kto","kiedy","gdzie","ile","jakie","jaki","jaka","powiedz","cos","czym","kim","dlaczego","dziala","wynosi","aktualnie","obecnie","najnowsz","informacje"}
# "Przeszukaj internet ..." asks for checked sources, not a bare list.
# A capability question without a topic or a negated instruction is separate.
_EXPLICIT_READ = re.compile(
    r"(?iu)^(?:(?:teraz|proszę|prosze|to)[, ]+)*(?:(?:czy )?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys)\s+)?"
    r"(?:przeszukaj|przeszukać|przeszukac)(?:\s+mi)?\s+(?:internet|sieć|siec)(?:\s*[,;:]\s*|\s+)(.+)$"
)
def explicit_read_query(text):
    if not isinstance(text,str) or len(text)>350:return None
    match=_EXPLICIT_READ.fullmatch(text.strip())
    if not match:return None
    q=re.sub(r"(?iu)^(?:o|na temat|w poszukiwaniu|w sprawie)\s+","",match[1].strip()).rstrip(" .!?")
    q=re.sub(r"(?iu)[,;]\s*(?:podaj|pokaż|pokaz)\s+(?:mi\s+)?(?:linki?|źródła|zrodla)$","",q)
    plain=web_search.fold(q)
    if re.search(r"\b(?:moj\w*|moi\w*|moja|moje|twoj\w*|twoi\w*|twoja|twoje|nasz\w*|dane osobowe|adres zamieszkania|gdzie mieszka|nr konta|token\w*|hasl\w*|password\w*|pesel\w*)\b|[\\/]",plain):
        return ""
    import research_literal_phrase069
    q=research_literal_phrase069.restore(q,q)
    if q is None:return ""
    try:return web_search.check_query(q)
    except ValueError:return ""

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
    import research_literal_phrase069
    q=research_literal_phrase069.restore(q,text)
    if q is None:return None
    try:q=web_search.check_query(q)
    except ValueError:return None
    return q

def _terms(question):
    return {k for k in web_terms059.research_words(question) if len(k)>=3 or web_terms059.symbol(k)} - STOP


def _match(row, keys):
    words = web_terms059.research_words(row)
    exact, similar = web_terms059.match(keys, words)
    score = sum(6 if k in web_terms059.FORMATS else 2 for k in exact)
    return score + len(similar), len(exact), len(similar)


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

# Separate explicitly asked clauses only. Do not treat every "and" as a
# separate question. Each extra quote must match its own meaningful terms.
_MULTI = re.compile(r"(?:[,;]\s*(?:(?:a|i|oraz)\s+)?|\s+(?:a|i|oraz)\s+)(?=(?:ile|jaka|jaki|jakie|kiedy|gdzie|czy|jak)\b)")

def _facets(question, rows):
    clauses = _MULTI.split(web_search.fold(question).strip(" .!?"))
    if not 2 <= len(clauses) <= 3:
        return None
    selected = []
    for clause in clauses:
        keys = _terms(clause) - {"kosztuje","kosztuja","kosztowac","podaj","wynosi","wynosza","prosze"}
        if not keys:
            return None
        # Require all substantive terms in the asked clause; avoid matching
        # generic price language alone.
        # Rank with the same conservative inflection rules as ordinary search.
        eligible = []
        for row in rows[:300]:
            if not isinstance(row,str):continue
            words = web_terms059.research_words(row)
            exact, similar = web_terms059.match(keys, words)
            if exact | similar == keys:
                eligible.append(row)
        ranked = _rank(eligible, clause)
        if ranked and ranked[0] not in selected:
            selected.append(ranked[0])
    return selected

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
    for _,source in (blender,godot):
        if not format_support059.proof(source["url"],source.get("comparison_evidence",[])):
            return ""
    return (f"Jeśli chcesz łatwo przenieść model razem z teksturami, wybrałbym GLB. Pakuje obsługiwane tekstury i siatkę w jeden plik [S{blender[0]}]. "
            f"Oddzielny glTF jest wygodny, gdy chcesz osobno edytować tekstury. Zachowaj powiązane pliki [S{blender[0]}]. "
            f"Dokumentacja Godota opisuje oddzielny eksport tekstur [S{godot[0]}]. Nie oznacza to gwarancji przeniesienia wszystkich materiałów.\n")
def run(question,q,search=None,reader=None,progress=None,preview=None,exclude=None,prefer_full=False,freshness=False,search_observer=None):
    import research_resume054
    progress=progress or (lambda text:None)
    preview=preview or (lambda event:None)
    if search is None:
        def search(q):
            if docs_discovery.selected_roots(q):
                try:return docs_discovery.search(q)
                except (ValueError,OSError,TimeoutError,http.client.HTTPException):pass
            research_stop059.check()
            return web_search.search(q)
    reader=reader or public_web.read_url
    q=web_search.check_query(q)
    research_stop059.begin()
    progress("Szukam publicznych informacji…")
    research_stop059.check()
    try:result=search(q)
    except (ValueError,OSError,TimeoutError,http.client.HTTPException) as error:
        import search_failure068
        detail="\n"+error.report if isinstance(error,search_failure068.Unavailable) else ""
        return "Nie udało mi się uzyskać wyników z dostępnych publicznych wyszukiwarek. Nie będę zgadywać."+detail+research_resume054.HINT,[],[]
    research_stop059.check()
    if search_observer is not None:search_observer(result)
    provider=str(result.get("provider","Publiczne wyniki"))[:180];rows=result.get("links",[])
    site=result.get("site_host")
    if site:
        import site_research055
        rows=[r for r in rows[:5] if isinstance(r,dict) and site_research055.matches(r.get("url"),site)]
    official=result.get("scope")=="official_docs"
    import research_literal_phrase069
    format_query=official and not research_literal_phrase069.requested(q) and {"glb","gltf","texture"}.issubset(_terms(q))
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
    failures=[]
    candidates=len(ordered);limited=failed=irrelevant=duplicate=0
    wanted_hosts={_host(url) for url,_ in ordered} if official else set()
    import research_provenance069
    quotes=[];partial=[];mirrors067=[];related069=[];fresh067=[];related_conflicts069=0
    # Weak one-word matches must not monopolize all three retained slots.
    # Only ordinary single-facet requests are affected; specific docs and
    # definition/comparison heuristics retain their established behavior.
    keys=_terms(q)
    import research_numbers066,section_evidence066,source_freshness067
    import research_literal_phrase069
    phrase_requested=research_literal_phrase069.requested(q)
    numbers=research_numbers066.constraints(q) if prefer_full and not official or phrase_requested else (set(),set(),[])
    strict_numbers=any(numbers) or phrase_requested
    numeric_skipped=0
    def retain(a,excerpts,precise):
        nonlocal definition
        if a.get("table_rows069"):
            import research_table_rows069
            sources.append(a);quotes.append("")
            lines.append(f"[S{len(sources)}] "+"\n".join(research_table_rows069.line(m) for m in research_table_rows069.matches(a.get("table_capture"),q)))
            return
        sources.append(a);quotes.append(excerpts[0])
        if precise and definition is None:definition=(len(sources),precise)
        context=section_evidence066.saved_label(a)
        lines.append(f"[S{len(sources)}] "+((context+"\nCytat z treści: ") if context else "")+" • ".join("„"+x+"”" for x in excerpts))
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
        research_stop059.check()
        try:
            page=reader(url)
            research_stop059.check()
            a=page_evidence.anchor(page)
        except public_web.RateLimit:
            limited+=1;blocked_hosts.add(_host(url));progress("Limit odczytów: "+_host(url));continue
        except (ValueError,OSError,TimeoutError,http.client.HTTPException,KeyError,TypeError) as error:
            research_stop059.check()
            failed+=1
            failure=f"Nie odczytałem {_host(url)} ({public_web.issue(error)})."
            if failure not in failures:failures.append(failure)
            progress(failure)
            continue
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
        original_body=body
        if strict_numbers:body=[x for x in body if research_numbers066.permits(x,numbers)]
        multi=_facets(q,body)
        excerpts=_rank(body,q) if multi is None else multi
        precise=definition_evidence.select(question,page.get('title',''),body) if multi is None else None
        if format_query:
            proof=format_support059.proof(a["url"],body)
            if proof:
                a["comparison_evidence"]=proof
                excerpts=proof[:1]
        if precise and strict_numbers and not research_numbers066.permits(precise,numbers):precise=None
        if precise:excerpts=[precise]
        context=None
        if prefer_full and not official and multi is None and not precise and (not excerpts or sum(_match(excerpts[0],keys)[1:])<len(keys)):
            context=section_evidence066.select(page,q,body,keys)
            if context:excerpts=[context[1]]
        # Attempt count and retained source numbers are distinct. An unrelated
        # page must not be mistaken for an excerpt used in the answer.
        title=public_web.clean(page.get("title",""),180) or "Odczytana strona"
        prefix=f"Próba {attempts}/{candidates} · "
        # A complete actual rectangular table may answer the natural
        # question even when short cells cannot form a prose citation.
        if prefer_full and not official and multi is None and not precise and (not excerpts or sum(_match(excerpts[0],keys)[1:])<len(keys)):
            import research_table_rows069
            tabular=research_table_rows069.matches(page.get("table_capture"),q)
            if tabular:
                cell=tabular[0]["cells"][-1]
                a.update(excerpts=[cell],citation_indexes=[],table_rows069=True)
                preview({"url":a["url"],"title":title,"text":prefix+"kandydat tabelaryczny (bez numeru źródła)\n"+research_table_rows069.line(tabular[0])})
                partial.append((2*len(keys)+1,a,[cell],None))
                research_stop059.check()
                continue
        if not excerpts:
            numeric_missing=strict_numbers and bool(original_body) and not body
            numeric_skipped+=int(numeric_missing)
            reason=("Nie znaleziono fragmentu spełniającego cytowaną frazę i pozostałe ograniczenia" if phrase_requested else "Nie znaleziono dokładnego zapisu wskazanej liczby, wersji lub daty") if numeric_missing else "Brak pasującego tekstu" if body else "Brak tekstu do porównania"
            preview({"url":a["url"],"title":title,"text":prefix+"pominięto. "+reason+"."})
            irrelevant+=1
            progress(reason+": "+_host(a["url"]))
            continue
        weak=prefer_full and not official and multi is None and not precise and len(keys)>1 and sum(_match(excerpts[0],keys)[1:])<len(keys)
        # A copied passage is not new evidence. Reserve slots for a genuinely
        # different full body passage and only fall back to mirrors at the end.
        mirrored=not freshness and prefer_full and not official and multi is None and not precise and not weak and any(
            public_web.clean(excerpts[0],350)==public_web.clean(v,350) for v in quotes)
        related=(not freshness and prefer_full and not official and multi is None and not precise and not weak and research_provenance069.related(a,sources))
        if related or mirrored:
            contrary=research_provenance069.contrary(body,sources,q)
            if contrary:
                if related:related_conflicts069+=1
                excerpts=list(dict.fromkeys([contrary]+excerpts))[:3]
                related=mirrored=False
        caption=("częściowy kandydat z kontekstem sekcji (bez numeru źródła)" if context else "częściowy kandydat (bez numeru źródła)") if weak else ("powtórzony cytat, kandydat rezerwowy (bez numeru źródła)" if mirrored else "wspólna deklaracja pochodzenia, kandydat rezerwowy (bez numeru źródła)" if related else "kandydat do porównania daty (bez numeru źródła)" if freshness else f"źródło [S{len(sources)+1}]")
        # Keep bounded literal evidence from this confirmed source.
        cited=list(dict.fromkeys(excerpts+a.get("comparison_evidence",[])))[:3]
        a["excerpts"]=list(dict.fromkeys(cited+a["excerpts"][:32]))[:32]
        a["citation_indexes"]=list(range(len(cited)))
        if context:a["section_context066"]={"heading":context[0],"body_index":0}
        # Save positions, not another copy of the page. A follow-up may ask
        # about a different paragraph from the one quoted in the first answer.
        paragraphs = set(body).union(cited)
        positions = [i for i, line in enumerate(a["excerpts"]) if line in paragraphs]
        if len(positions) > len(cited):
            a["body_indexes"] = positions
        research_stop059.remember_public068(a)
        preview({"url":a["url"],"title":title,
                 "text":prefix+caption+"\n"+_reason(q,excerpts[0],precise)
                        +"\n"+(("Nagłówek sekcji: „"+context[0]+"”\n") if context else "")+public_web.clean(excerpts[0],350)})
        research_stop059.check()
        progress("Odczytano: "+_host(a["url"]))
        if weak:
            # Keep candidate evidence bounded and use only if all stronger
            # candidates have been considered. Search order breaks ties.
            partial.append(((len(keys) if context else 0)+sum(_match(excerpts[0],keys)[1:]),a,excerpts,precise))
        elif freshness:fresh067.append((a,excerpts,precise))
        elif mirrored:mirrors067.append((a,excerpts,precise))
        elif related:related069.append((a,excerpts,precise))
        else:retain(a,excerpts,precise)
    research_stop059.check()
    if freshness:
        # Scan the existing five-page bound, then prioritize valid date
        # declarations within full matches. No metadata can promote weak text.
        for a,excerpts,precise in sorted(fresh067,key=lambda item:source_freshness067.rank(item[0]),reverse=True):
            if any(public_web.clean(excerpts[0],350)==public_web.clean(v,350) for v in quotes):
                mirrors067.append((a,excerpts,precise))
            elif len(sources)<3:retain(a,excerpts,precise)
    retained_related=min(len(related069),max(0,3-len(sources)))
    for a,excerpts,precise in related069[:retained_related]:retain(a,excerpts,precise)
    retained_mirrors=min(len(mirrors067),max(0,3-len(sources)))
    for a,excerpts,precise in mirrors067[:retained_mirrors]:retain(a,excerpts,precise)
    full_count=len(sources)
    for _,a,excerpts,precise in sorted(partial,key=lambda x:-x[0])[:max(0,3-full_count)]:retain(a,excerpts,precise)
    coverage=research_coverage054.summary(candidates,attempts,len(sources),limited,failed,irrelevant,duplicate)
    if failures:coverage+="\n".join(failures)+"\n"
    if strict_numbers and not phrase_requested:coverage+=f"Wymagam dokładnego zapisu liczb, wersji lub dat z pytania; odrzucono {numeric_skipped} stron bez takiego fragmentu. Nie utożsamiam innych wersji ani jednostek.\n"
    if phrase_requested:coverage+=f"Wymagam dokładnego, ciągłego zapisu cytowanej frazy i pozostałych ograniczeń; odrzucono {numeric_skipped} stron bez takiego fragmentu. Nie łączę odrębnych słów.\n"
    if not sources:
        return "Wyniki wyszukiwania: "+provider+". Nie znalazłem pasującego tekstu w rzeczywiście otwartych stronach. Nie potwierdzam odpowiedzi."+(("\n"+coverage.strip()) if coverage else "")+research_resume054.HINT,[],[]
    links=[a["url"] for a in sources]
    text="Sprawdziłem publiczne strony ("+str(len(sources))+" ze znalezionych wyników).\nZakres: "+provider+".\n"
    hosts={_host(u) for u in links}
    if len(hosts)==1:text+="Jedna witryna — bez niezależnego porównania.\n"
    else:text+="Odczytane różne domeny: "+str(len(hosts))+". Niezależność wydawców niepotwierdzona.\n"
    text+=coverage
    if freshness:text+="Porównano daty deklarowane przez strony w dostępnych odczytach. Pierwszeństwo nowszych poprawnych deklaracji wśród pełnych dopasowań; data nie potwierdza aktualności zdarzeń.\n"
    if mirrors067:text+=f"Powtórzone dosłowne cytaty: {len(mirrors067)}; zachowane rezerwowo: {retained_mirrors}. Pierwszeństwo mają różne fragmenty. Różny tekst nie dowodzi niezależności źródeł.\n"
    if related069:text+=f"Wspólne deklaracje pochodzenia: {len(related069)}; zachowane rezerwowo: {retained_related}. Preferuję inne odczyty, lecz deklaracje nie dowodzą niezależności.\n"
    if related_conflicts069:text+=f"Sprzeczne porównywalne wartości zachowane mimo wspólnych deklaracji pochodzenia: {related_conflicts069}.\n"
    if partial:
        text+=f"Pierwszeństwo pełnych dopasowań: {full_count}; częściowe fragmenty w odpowiedzi: {len(sources)-full_count}. Dopasowanie haseł nie dowodzi prawdziwości.\n"
        contextual=sum(bool(section_evidence066.saved_label(a)) for a in sources)
        if contextual:text+=f"Kontekst sekcji: {contextual} spośród częściowych odczytów. Nagłówek i cytat pokazuję osobno.\n"
        if len(sources)>full_count:text+="Częściowe źródła [S%d]–[S%d] nie rozstrzygają całego pytania.\n"%(full_count+1,len(sources))
    text+=research_checks059.summary(quotes[:full_count] if partial else quotes)
    comparison=_format_comparison(q,sources) if official else ""
    if comparison:text+=comparison
    for a in sources:
        a.pop("comparison_evidence",None)
    if not comparison and definition:text+=f"Krótka definicja z odczytanej strony [S{definition[0]}]: „{definition[1]}”\n"
    elif not comparison:text+="Znalezione fragmenty, nie pełne potwierdzenie:\n"+"\n".join(lines)
    else:text+="\nŹródła i odczytane fragmenty są dostępne poniżej."
    text+="\nŹródła odczytane przez Boba:\n"+"\n".join(f"[S{i}] {u}" for i,u in enumerate(links,1))
    return text,links,sources
