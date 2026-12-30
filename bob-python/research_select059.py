"""Read only explicitly selected public search results (one to three indices)."""
import re
import public_web, web_search
def request(text):
    if not isinstance(text,str) or len(text)>120:return None
    t=web_search.fold(text).rstrip(" .!?")
    m=re.fullmatch(r"(?:(?:prosze|teraz|a teraz|to)[ ,:]+)*(?:przeczytaj|sprawdz|przejrzyj)\s+(?:wyniki|wynik)\s+([0-9]+(?:\s*(?:,|i|oraz)\s*[0-9]+){0,4})(?:\s+i\s+(?:podsumuj|porownaj je))?",t)
    if not m:return None
    try:indices=[int(x) for x in re.findall(r"\d+",m[1])]
    except ValueError:return []
    return indices if 1<=len(indices)<=3 and len(set(indices))==len(indices) and all(1<=n<=5 for n in indices) else []
def saved(anchor,indices):
    if not indices or not isinstance(anchor,dict) or anchor.get("kind")!="search" or anchor.get("scope","web") not in {"web","wiki","github","stack","crossref"}:return None
    try:
        q=web_search.check_query(anchor.get("query"))
        rows=anchor.get("links")
        if not isinstance(rows,list):return None
        chosen=[rows[n-1] for n in indices]
        urls=set()
        for row in chosen:
            if not isinstance(row,dict) or not isinstance(row.get("url"),str):return None
            public_web.validate(row["url"])
            if row["url"] in urls:return None
            urls.add(row["url"])
        return q,{"provider":"Wybrane zapisane publiczne wyniki (bez ponownego wyszukiwania)","links":chosen}
    except (ValueError,TypeError,IndexError,KeyError):return None
