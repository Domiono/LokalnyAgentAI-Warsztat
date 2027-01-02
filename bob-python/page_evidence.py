"""Find exact excerpts in a locally saved, bounded public page capture.
No network, no LLM, and no instructions from a webpage are executed."""
import re
import web_terms059
from capture_time053 import now_ms
from public_web import fold, validate, clean

MARKER="Poprzednia odpowiedź zawierała dane ze źródła publicznego. Nie przekazuję ich modelowi. Aby sprawdzić treść, użyj wyszukiwania na odczytanej stronie."
STOP={"co","to","jest","na","tej","stronie","o","dla","czy","jak","i","w","z","ze","sie","od","do","a","mi","tam","podaj"}
def command(text):
    t=fold(text.strip()).rstrip(" .!?")
    if t in ("pokaz wiecej tresci","pokaz cala odczytana tresc","pokaz fragmenty strony","pokaz wiecej ze strony"):
        return ""
    m=re.fullmatch(r"(?:(?:mozesz|prosze) )?(?:(?:znajdz|wyszukaj|poszukaj|sprawdz) na tej stronie|co (?:na tej stronie|ta strona) (?:napisano|mowi|podaje) o)\s+(.+)",t)
    return _original_query(m.group(1).strip(),text) if m else None

def snapshot(r):
    parts=[r.get("title",""),r.get("description","")]+(r.get("evidence") or r.get("headings",[])+r.get("paragraphs",[]))
    return list(dict.fromkeys(clean(x,350) for x in parts if isinstance(x,str) and clean(x,350)))[:128]

def anchor(r,*,direct=False):
    host,_=validate(r["url"])
    a={"kind":"web","host":host,"url":r["url"],"links":r.get("links",[])[:8],"excerpts":snapshot(r),"read_at_epoch_ms":now_ms()}
    if direct and isinstance(r.get("actual_body069"),list):
        body={clean(v,350) for v in r["actual_body069"] if isinstance(v,str)}
        a["page_body_indexes069"]=[i for i,v in enumerate(a["excerpts"]) if v in body]
    if isinstance(r.get("table_capture"),dict):a["table_capture"]=r["table_capture"]
    if isinstance(r.get("source_dates065"),dict):a["source_dates065"]=r["source_dates065"]
    if isinstance(r.get("source_identity065"),dict):a["source_identity065"]=r["source_identity065"]
    if isinstance(r.get("external_refs068"),list):a["external_refs068"]=r["external_refs068"][:8]
    if isinstance(r.get("internal_refs069"),list):a["internal_refs069"]=r["internal_refs069"][:8]
    return a

MAX_QUERY_TERMS = 8
SHORTEN = "Podaj najwyżej osiem różnych haseł. Sprawdzę je wszystkie."


def local_keys(query):
    return {word for word in web_terms059.local_words(query, query=True)
            if (len(word) >= 2 or word.isdecimal()) and word not in STOP}


def matches(rows, keys, *, standalone=True):
    """Best coverage first. Prefer exact terms, then preserve document order."""
    scored = []
    for row in rows:
        words = web_terms059.local_words(row)
        exact, similar = web_terms059.match(keys, words, standalone=standalone, local=True)
        if exact or similar:
            scored.append((exact | similar, len(exact) * 2 + len(similar), row))
    return sorted(scored, key=lambda item: (-len(item[0]), -item[1]))


def _visible(rated, total):
    """Maximise the terms actually shown in a two-quote history preview."""
    if len(rated) == 1 or len(rated[0][0]) == total:
        return rated[:2], len(rated[0][0])
    # At most 128 rows and eight terms. A single greedy choice can miss a
    # pair which covers the complete query. For each distinct coverage keep
    # only the strongest match, which also bounds repeated-content costs.
    best, covered = [], 0
    by_terms = {}
    for item in rated:
        by_terms.setdefault(frozenset(item[0]), item)
    unique = list(by_terms.values())
    for i, first in enumerate(unique):
        for j in range(i + 1, len(unique)):
            second = unique[j]
            n = len(first[0] | second[0])
            if n > covered:
                best, covered = [first, second], n
                if n == total:
                    return best, covered
    return best, covered


LITERAL_OK="Dokładne wyrażenie w rzeczywiście zapisanej treści"
LITERAL_HOLD="Nie znalazłem dokładnego wyrażenia w potwierdzonej zapisanej treści"
LITERAL_BAD="Nieprawidłowe cudzysłowy. Podaj pełne wyrażenie w cudzysłowie."
def _original_query(query,text):
    import research_literal_phrase069 as literal
    if not literal.requested(text):return query
    return literal.restore(query,text) or '"'
def _actual_rows(row):
    # A direct capture carries exact body offsets, not arbitrary headings or metadata.
    if "citation_indexes" in row:
        import research_audit059 as audit
        return audit.passages(row)
    indexes=row.get("page_body_indexes069");parts=row.get("excerpts")
    if not isinstance(parts,list) or len(parts)>128 or not isinstance(indexes,list) or not all(type(i) is int and 0<=i<len(parts) for i in indexes) or sorted(set(indexes))!=indexes:return []
    return [parts[i] for i in indexes if isinstance(parts[i],str) and parts[i]==clean(parts[i],350)]
def _bound_rows(row):
    # None is an older unindexed capture; [] is an indexed capture with
    # no usable body. Never silently substitute metadata for the latter.
    markers=("citation_indexes","body_indexes","page_body_indexes069")
    if not any(key in row for key in markers):
        return None
    parts=row.get("excerpts")
    if not isinstance(parts,list) or not 1<=len(parts)<=128:
        return []
    def valid(ids,*,allow_empty=False,sorted_ids=False):
        return (isinstance(ids,list) and (allow_empty or bool(ids)) and
                len(ids)<=len(parts) and all(type(i) is int and 0<=i<len(parts) for i in ids) and
                len(set(ids))==len(ids) and (not sorted_ids or sorted(ids)==ids) and
                all(isinstance(parts[i],str) and parts[i] and parts[i]==clean(parts[i],350) for i in ids))
    if "citation_indexes" in row:
        ids=row["citation_indexes"]
        if not valid(ids) or len(ids)>3 or "page_body_indexes069" in row:return []
        if "body_indexes" in row:
            body=row["body_indexes"]
            if not valid(body,sorted_ids=True) or not set(ids).issubset(body):return []
    elif "body_indexes" in row or not valid(row.get("page_body_indexes069"),allow_empty=True,sorted_ids=True):
        return []
    return _actual_rows(row)

LEGACY_NOTE="Zapis bez oznaczenia fragmentów treści (np. ze starszej wersji): mogą to być metadane; nie potwierdzam cytatu z treści."
BODY_HOLD="Nie ma potwierdzonych fragmentów treści w zapisanym odczycie strony. Nie odczytuję jej ponownie."

def _literal_rows(row,query):
    import research_literal_phrase069 as literal,research_numbers066
    constraints=research_numbers066.constraints(query);keys=local_keys(query)
    if constraints[2] is None:return None
    if len(keys)>MAX_QUERY_TERMS:return None
    rows=[v for v in (_bound_rows(row) or []) if research_numbers066.permits(v,constraints)]
    if not keys:return rows
    return [v for covered,_,v in matches(rows,keys) if covered==keys]

def result(saved,query):
    if not isinstance(saved,dict) or saved.get("kind")!="web" or not saved.get("url") or not isinstance(saved.get("excerpts"),list):
        return "Najpierw odczytaj publiczną stronę. Potem napisz np. „znajdź na tej stronie cennik”."
    url=saved["url"];validate(url)
    rows=list(dict.fromkeys(clean(x,350) for x in saved["excerpts"][:128] if isinstance(x,str) and clean(x,350)))
    if not rows:return "Nie ma zapisanych fragmentów tej strony. Odczytaj ją ponownie."
    note = ""
    import research_literal_phrase069 as literal
    if literal.requested(query):
        if len(query)>120:return SHORTEN
        if literal.constraints(query) is None:return LITERAL_BAD
        if len(local_keys(query))>MAX_QUERY_TERMS:return SHORTEN
        exact=_literal_rows(saved,query)
        if not exact:return LITERAL_HOLD+". Nie sprawdzałem całej witryny ani nie pobierałem ponownie.\nŹródło: "+url
        return LITERAL_OK+" (bez internetu):\n"+"\n".join("• „"+v+"”" for v in exact[:4])+"\nŹródło: "+url
    bound=_bound_rows(saved)
    legacy=bound is None
    if not legacy:
        rows=bound
        if not rows:return BODY_HOLD+"\nŹródło: "+url
    if query:
        if len(query)>120:return "Podaj krótsze hasło do znalezienia na tej stronie."
        keys = local_keys(query)
        if not keys:return "Podaj konkretne hasło, np. „cennik” lub „godziny otwarcia”."
        if len(keys) > MAX_QUERY_TERMS:
            return SHORTEN
        scored = matches(rows, keys)
        if not scored:return "Nie znalazłem pasującego fragmentu w zapisanym odczycie strony. To nie znaczy, że informacji nie ma na całej witrynie.\nŹródło: "+url
        rows = [text for found, _, text in scored if len(found) == len(keys)][:4]
        if not rows:
            note = "Żaden fragment nie zawiera wszystkich haseł. Poniżej pokazuję częściowe dopasowania.\n"
            rows = [text for _, _, text in scored[:4]]
    else:rows=rows[:8]
    return note + ((LEGACY_NOTE+"\nFragmenty nieoznaczonego zapisu:\n") if legacy else "Fragmenty zapisanego odczytu (cytaty ze strony, nie nowe wyszukiwanie):\n")+"\n".join("• „"+r+"”" for r in rows)+"\nŹródło: "+url

# Explicit offline retrieval over the existing bounded conversation only.
# No extra store, no model prompt, no network, no result from a search snippet.
def history_command(text):
    t=fold(text.strip())
    m=re.fullmatch(r"(?:(?:mozesz|prosze) )?(?:(?:przeszukaj|wyszukaj|znajdz|poszukaj|sprawdz|szukaj) (?:w )?(?:zapisan(?:e|ych)|odczytan(?:e|ych)|przeczytan(?:e|ych)) stron(?:ach|y)?|(?:przeszukaj|szukaj|wyszukaj) lokalna historie stron)[: ]*(.*)",t)
    return _original_query(m.group(1).strip(" .!?"),text) if m else None

def history_search(anchors,query):
    header="Lokalne wyszukiwanie przeczytanych stron (bez internetu):"
    if len(query)>120:return header+" Podaj krótsze hasło (do 120 znaków).",[]
    import research_literal_phrase069 as literal
    if literal.requested(query):
        if literal.constraints(query) is None:return LITERAL_BAD,[]
        if len(local_keys(query))>MAX_QUERY_TERMS:return SHORTEN,[]
        links=[];out=[LITERAL_OK+" (bez internetu):"];seen=set()
        for row in anchors[:40]:
            if not isinstance(row,dict) or row.get("kind")!="web":continue
            u=row.get("url")
            try:validate(u)
            except (TypeError,ValueError):continue
            if u in seen:continue
            seen.add(u)
            found=_literal_rows(row,query)
            if not found:continue
            links.append(u);out.append(f"[S{len(links)}] "+u+"\n"+"\n".join("• „"+v+"”" for v in found[:2]))
            if len(links)>=4:break
        return ("\n".join(out) if links else LITERAL_HOLD+". Nie sprawdzałem całych witryn ani nie pobierałem ponownie."),links
    keys = local_keys(query)
    if len(keys) > MAX_QUERY_TERMS:
        return header + " " + SHORTEN, []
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
        bound=_bound_rows(a)
        legacy=bound is None
        rated = matches(rows if legacy else bound, keys, standalone=False)
        if rated and set().union(*(item[0] for item in rated)) == keys:
            chosen, visible = _visible(rated, len(keys))
            hits.append((sum(item[1] for item in chosen), pos, url, [item[2] for item in chosen], visible,legacy))
    if not hits:return header+" Nie znalazłem wszystkich haseł w zachowanych fragmentach. To nie jest przeszukanie internetu ani całych witryn.",[]
    hits.sort(key=lambda x:(-x[0],x[1]))
    links=[];lines=[header]
    for i, (_, _, url, rows, visible,legacy) in enumerate(hits[:4], 1):
        links.append(url)
        text = f"[S{i}] " + ((LEGACY_NOTE+" ") if legacy else "") + " • ".join("„" + row + "”" for row in rows)
        if visible < len(keys):
            text += f" (w tych fragmentach {visible}/{len(keys)} haseł, reszta w dalszej części odczytu)"
        lines.append(text)
    lines.append("To zapisany odczyt, nie aktualna treść strony. Źródła odczytane przez Boba:")
    lines.extend(f"[S{i}] {u}" for i,u in enumerate(links,1))
    return "\n".join(lines),links
