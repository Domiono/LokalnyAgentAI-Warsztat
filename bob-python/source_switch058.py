"""Explicit natural follow-up to the immediately preceding public search/research."""
import re
import web_search
def request(text):
 if not isinstance(text,str) or len(text)>120:return None
 t=web_search.fold(text).rstrip(" .!?")
 m=re.fullmatch(r'(?:(?:a|to|teraz)\s+)?(?:(?:sprawdz|poszukaj|wyszukaj|szukaj)(?:\s+(?:tego|to|tez|takze))?\s+)?(?:w|na)\s+(wikipedii|githubie|github|stack\s*overflow|crossref|internecie|sieci)',t)
 if not m:return None
 name=m[1]
 # Existing bare "sprawdź w internecie" can re-open an explicitly named page.
 if name in {"internecie","sieci"} and not re.fullmatch(r"a (?:w|na) (?:internecie|sieci)",t):return None
 return "wiki" if name=="wikipedii" else "github" if name.startswith("github") else "stack" if name.startswith("stack") else "crossref" if name=="crossref" else "web"
def query(anchor):
 if not isinstance(anchor,dict):return None
 kind=anchor.get("kind")
 if kind=="search":
  if anchor.get("scope","web") not in {"web","wiki","github","stack","crossref"} or not isinstance(anchor.get("links"),list) or not anchor["links"]:return None
  value=anchor.get("query")
 elif kind=="research":
  if not isinstance(anchor.get("sources"),list) or not anchor["sources"]:return None
  value=anchor.get("research_query")
 else:return None
 try:return web_search.check_query(value)
 except (ValueError,TypeError):return None
def run(scope,q):
 if scope=="crossref":
  import crossref057
  return crossref057.search(q)
 if scope=="web":return web_search.search(q)
 return web_search.specialized(scope,q)
