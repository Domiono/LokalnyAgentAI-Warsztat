"""Refine the immediate public research topic with a new factual aspect.
Keep the original topic separate from subsequent facets; never widen a
single-site search, direct pair, or specialized provider without permission.
"""
import re,public_web,web_search,research,site_research055,source_switch058
HOLD="Najpierw podaj publiczny temat lub dokładne pytanie. Nie zgaduję, do czego się odnosisz, ani nie rozszerzam wcześniejszego zakresu."
ASPECTS={
 "ile(?: to| on| ona)? kosztuje":"cena koszt",
 "czy (?:to |on |ona )?(?:jest )?(?:darmow[eya]|bezplatn[eya])":"cena bezpłatny",
 "jakie (?:ma |sa )?wymagania(?: sprzetowe| systemowe)?":"wymagania sprzętowe systemowe",
 "jaka (?:jest |ma )?licencja":"licencja",
 "(?:jak |gdzie )?(?:go |ja |to )?zainstalowac":"instalacja",
 "kiedy (?:to )?powstal[ao]?":"data powstania",
}
def request(text):
    if not isinstance(text,str) or len(text)>150:return None
    t=web_search.fold(text).rstrip(" .!?")
    if not t.startswith("a "):return None
    tail=t[2:]
    for regex,value in ASPECTS.items():
        if re.fullmatch(regex,tail):return value
    m=re.fullmatch(r"co z\s+(.{2,65})",tail)
    if m:return m[1]
    return None

def safe(q):
    if not isinstance(q,str) or public_web.domains(q):return None
    if re.search(r"(?i)\b(?:site|repo|inurl|filetype)\s*:|[\\/:<>\x00-\x1f]",q):return None
    return research.explicit_read_query("Przeszukaj internet "+q) or None

def plan(a,aspect):
    if not isinstance(a,dict):return None
    if a.get("kind")=="search" and a.get("scope","web")!="web":return None
    if a.get("kind")=="research" and ("research_direct" in a or a.get("research_provider061","web")!="web"):return None
    previous=source_switch058.query(a)
    if previous is None:return None
    root=safe(a.get("research_topic061",previous));facet=safe(aspect)
    if root is None or facet is None:return None
    q=safe(root+" "+facet)
    if q is None or len(q)>180:return None
    site=None
    if "research_site" in a:
        try:site=site_research055.host(a["research_site"])
        except (ValueError,TypeError):return None
    return root,q,site

def carry(old,new):
    if not isinstance(old,dict) or not isinstance(new,dict) or new.get("kind")!="research" or old is new:return new
    prior=old.get("research_query") if old.get("kind")=="research" else old.get("query")
    if prior!=new.get("research_query"):return new
    root=safe(old.get("research_topic061"))
    if root:new["research_topic061"]=root
    scope=old.get("research_provider061",old.get("scope","web"))
    if scope in ("wiki","github","stack","crossref"):new["research_provider061"]=scope
    return new
