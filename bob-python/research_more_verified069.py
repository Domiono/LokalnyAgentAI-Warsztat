"""Continue a validated ordinary public goal without losing its actual evidence.
The bounded next pass keeps a separate attempted-address ledger. No automatic
retry of a failed provider, no widening of explicitly scoped research.
"""
import public_web,research,research_audit059,research_refine061,research_more054,research_synthesis068,research_stop059
KEY="research_more_verified069"
HELD="Nie uzyskałem nowego pasującego odczytu. Zachowuję poprzednie źródła i ich numery."
LIMIT="Wykonałem już trzy ograniczone rundy tego researchu. Zadaj nowe, dokładniejsze pytanie."
def requested(a):
    if not isinstance(a,dict) or not research_audit059._sources(a):return False
    if any(k in a for k in ("research_site","research_direct","research_bundle","verification_claim066","natural_matrix066")) or a.get("research_provider061","web")!="web":return False
    data=a.get(research_synthesis068.KEY)
    if not isinstance(data,dict) or data.get("time") not in ("fresh_capture_not_current_proof","cached_not_current"):return False
    return (a.get(KEY) is True or isinstance(a.get("goal_public068"),dict)) and bool(data.get("full_sources"))

def run(a,prior,progress=None,preview=None):
    q,rounds,known=prior
    if rounds>=research_more054.MAX_ROUNDS:return LIMIT,a
    if research_refine061.safe(q)!=q:return "Nie potwierdziłem publicznego zakresu poprzedniego pytania. Nie wysyłam nowego zapytania.",a
    seen=list(known)
    def remember(u):
        try:key=public_web.validate(u)
        except (ValueError,TypeError):return
        if len(seen)<12 and not any(public_web.validate(v)==key for v in seen):seen.append(u)
    def read(u):
        remember(u);page=public_web.read_url(u)
        if public_web.validate(page["url"])[0]==public_web.validate(u)[0]:remember(page["url"])
        return page
    def candidate(event):
        if preview:preview({**event,"text":"Kandydat do nowej rundy; numeracja końcowa po sprawdzeniu.\n"+event.get("text","").replace("źródło [S","odczyt [R")})
    answer,links,sources=research.run(q,q,reader=read,progress=progress,preview=candidate,exclude=known,prefer_full=True)
    research_stop059.check()
    if links:
        kept=research_refine061.carry(a,research_more054.anchor(q,links,sources,seen,rounds+1,a.get("research_all",[])))
        data,_,report=research_synthesis068.assess(kept,q)
        if data.get("full_sources"):
            kept.update({KEY:True,research_synthesis068.KEY:data})
            return research_synthesis068.attach(answer,report,data["state"]),kept
        # A partial new result does not replace a confirmed previous anchor.
        answer="Nowe odczyty zawierały tylko częściowe dopasowania, nie potwierdziły całego pytania."
    return answer+"\n"+HELD,{**a,KEY:True,"research_round":rounds+1,"research_seen":seen[:12]}
