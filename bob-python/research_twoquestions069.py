"""Plan two independent ordinary public questions from one natural request.
Each clause passes the existing public goal authorization independently.
Actual per-question body evidence only, bounded search, no model/private context.
"""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
import goal_public_research068 as goal,research,research_audit059 as audit,research_numbers066 as numbers,research_stop059,public_web,page_evidence,goal_contract068 as contract,research_literal_phrase069
HOLD="Rozdziel te pytania na dwa samodzielne publiczne tematy. Nie wysłałem żadnego zapytania do internetu."
KEY="research_questions069"
HEAD=r"(?:co to(?: jest)?|czym jest|kim jest|jak dzia[łl]a|dlaczego|kiedy|gdzie|kto|ile|jakie s[ąa]|jaka jest|jaki jest)\b"
SEP=re.compile(r"(?iu)(?:\?\s*(?:(?:a|i|oraz)\s+)?|[,;]\s*(?:(?:a|i|oraz)\s+)?|\s+(?:a|i|oraz)\s+)(?="+HEAD+")")
ANAPHORA=re.compile(r"\b(?:jego|jej|ich|tego|tamtego|tamt[aeo]|ten|tutaj|tenze|on|ona|ono|one|to samo)\b")
def request(text):
    if not isinstance(text,str) or len(text)>300 or research_literal_phrase069.requested(text):return None
    clauses=SEP.split(text.strip())
    if len(clauses)==1 or research.query(clauses[0]) is None:return None
    if len(clauses)!=2 or sensitive(text) or scrub(text)!=text or goal.VETO.search(fold(text)):return ()
    result=[]
    for clause in clauses:
        q=research.query(clause)
        if not q or ANAPHORA.search(fold(q)) or not goal.authorized(clause,q,"natural") or not 1<=len(page_evidence.local_keys(q))<=page_evidence.MAX_QUERY_TERMS:return ()
        result.append((clause,q))
    return result if result[0][1]!=result[1][1] else ()
def match(row,q):
    keys=page_evidence.local_keys(q);required=numbers.constraints(q)
    return next((v for found,_,v in page_evidence.matches(audit.passages(row),keys) if found==keys and numbers.permits(v,required)),None)
def run(spec,progress=None,preview=None):
    if not spec:return HOLD,None
    cache={};seen=[];selected={};proof=[];out=["Dzielę polecenie na dwa samodzielne pytania publiczne; sprawdzam każde osobno."]
    completed=0;searches=0;provider_failed=False
    def read(u):
        if u not in seen and len(seen)<10:seen.append(u)
        page=public_web.read_url(u)
        if page["url"] not in seen and len(seen)<10:seen.append(page["url"])
        return page
    for i,(question,q) in enumerate(spec,1):
        research_stop059.check()
        if progress:progress(f"Sprawdzam pytanie {i}/2: {q}")
        out.append(f"\nPytanie {i}: {question.strip().rstrip(' ?!.')}?")
        available=[(k,row,match(row,q)) for k,row in cache.items()]
        if any(v for _,_,v in available):
            out.append("Drugie pytanie: wystarczył zachowany rzeczywiście odczytany fragment; bez nowego wyszukiwania.")
        elif provider_failed:
            out.append("Poprzednie wyszukiwanie było niedostępne. Nie ponawiam automatycznie połączenia.")
        else:
            searches+=1
            def show(event):
                if preview:preview({**event,"title":f"Pytanie {i}/2 — "+event.get("title",""),"text":event.get("text","").replace("źródło [S","odczyt [R")})
            answer,links,rows=research.run(question,q,progress=progress,preview=show,reader=read,exclude=seen[:],prefer_full=True)
            research_stop059.check()
            provider_failed=answer.startswith("Nie udało mi się uzyskać wyników")
            for u,row in zip(links,rows):
                if row.get("url")!=u or not audit.quoted(row):continue
                try:key=public_web.validate(u)
                except (ValueError,TypeError):continue
                cache.setdefault(key,row)
            available=[(k,row,match(row,q)) for k,row in cache.items()]
        hits=[]
        for key,row,v in available:
            if not v:continue
            if key not in selected:
                saved={k:row[k] for k in ("kind","url","read_at_epoch_ms","source_dates065","source_identity065","external_refs068","internal_refs069","links") if k in row}
                selected[key]=(saved,[],audit.passages(row))
            saved,quotes,body=selected[key]
            if v not in quotes:quotes.append(v)
            saved["excerpts"]=list(dict.fromkeys(quotes+body))[:32]
            saved["citation_indexes"]=list(range(len(quotes)))
            saved["body_indexes"]=list(range(len(saved["excerpts"])))
            n=list(selected).index(key)+1
            hits.append({"source":n,"quote_digest":contract.digest(v)})
            out.append(f"[S{n}] {row['url']}\n• „{v}”")
        proof.append({"query":q,"sources":hits})
        if hits:completed+=1
        else:out.append("Nie znalazłem pełnego pasującego tekstu dla tego pytania. Nie zgaduję.")
    out.append(f"Pytania z pełnym pasującym odczytem: {completed}/2. Liczba wyszukiwań: {searches}. Cytaty nie są niezależnym potwierdzeniem prawdziwości ani kompletności.")
    rows=[x[0] for x in selected.values()]
    anchor={"kind":"research","sources":[r["url"] for r in rows],"read_sources":rows,"research_bundle":True,KEY:proof} if rows else None
    return "\n".join(out),anchor
