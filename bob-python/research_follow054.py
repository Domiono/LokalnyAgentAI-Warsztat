"""Read previously found public results; never issue a second search."""
import re
import web_search

def requested(text):
    if not isinstance(text,str) or len(text)>160:return False
    return bool(re.fullmatch(r"(?:(?:prosze|teraz|a teraz|to)[ ,:]+)*(?:przeczytaj|otworz|sprawdz|przejrzyj)\s+(?:(?:te|wszystkie|znalezione|zapisane|powyzsze)\s+)*(?:wyniki(?: wyszukiwania)?|strony z wynikow|zrodla z (?:tych )?wynikow)(?:\s+i\s+(?:podsumuj|porownaj je|podaj zrodla))?[.!?]*",web_search.fold(text)))

def saved(anchor):
    if not isinstance(anchor,dict) or anchor.get("kind")!="search":return None
    try:q=web_search.check_query(anchor.get("query"))
    except ValueError:return None
    rows=anchor.get("links")
    if not isinstance(rows,list) or not rows:return None
    return q,{"provider":"Zapisana lista publicznych wyników (bez ponownego wyszukiwania)","links":rows[:5]}
