"""Continue within the explicitly selected public provider, never widen silently."""
import http.client
import public_web,research,research_more054,research_audit059,research_refine061,research_stop059,source_switch058
LABELS={"wiki":"polska Wikipedia","github":"publiczne repozytoria GitHub","stack":"Stack Overflow","crossref":"Crossref"}
HOLD="Nie potwierdziłem zakresu ostatniego researchu. Nie rozszerzam wyszukiwania."
HELD="Nie uzyskałem nowych potwierdzonych odczytów w tym zakresie. Zachowuję poprzednie źródła."
LIMIT="Wykonałem już trzy ograniczone rundy tego researchu. Zadaj nowe, dokładniejsze pytanie."
def requested(a):
    return isinstance(a,dict) and a.get("research_provider061","web")!="web" and not a.get("research_site") and not a.get("research_direct")
def allowed(scope,url):
    try:h,p=public_web.validate(url)
    except (ValueError,TypeError):return False
    return ((scope=="wiki" and h=="pl.wikipedia.org" and p.startswith("/wiki/"))
        or (scope=="github" and h=="github.com" and len(p.strip("/").split("/"))==2)
        or (scope=="stack" and h=="stackoverflow.com" and p.startswith("/questions/"))
        or (scope=="crossref" and h=="doi.org" and p.startswith("/10.")))
def run(a,prior,progress=None,preview=None):
    q,rounds,known=prior;scope=a.get("research_provider061")
    rows=research_audit059._sources(a)
    if scope not in LABELS or not rows or any(not allowed(scope,row["url"]) for _,row,_ in rows):return HOLD,a
    if rounds>=research_more054.MAX_ROUNDS:return LIMIT,a
    seen=list(known);head="Kontynuuję w wybranym źródle: "+LABELS[scope]+". Nie rozszerzam zakresu na inne wyszukiwarki."
    research_stop059.begin();research_stop059.check()
    if progress:progress(head)
    def search(_):
        found=source_switch058.run(scope,q)
        if found.get("query")!=q:raise ValueError("Inne pytanie")
        return {**found,"links":[r for r in found.get("links",[])[:5] if isinstance(r,dict) and allowed(scope,r.get("url"))]}
    def read(url):
        if not allowed(scope,url):raise ValueError("Poza zakresem")
        if url not in seen and len(seen)<12:seen.append(url)
        page=public_web.read_url(url)
        if not allowed(scope,page.get("url")):raise ValueError("Poza zakresem")
        return page
    answer,links,sources=research.run(q,q,search=search,reader=read,progress=progress,preview=preview,exclude=known,prefer_full=True)
    research_stop059.check()
    if links:
        kept=research_refine061.carry(a,research_more054.anchor(q,links,sources,seen,rounds+1,a.get("research_all",[])))
        return head+"\n"+answer,kept
    # Failed or exhausted round does not erase the actual previous answer or
    # permit repeated reads of a known irrelevant address.
    return head+"\n"+answer+"\n"+HELD,{**a,"research_round":rounds+1,"research_seen":seen[:12]}
