"""Bounded same-topic facet captures; restore actual citations, never new network.
The immediate public research anchor is the sole authorization and context.
"""
import research_refine061 as refine
import research_audit059 as audit
import research_reuse067 as reuse
import research_more054 as more
import public_web
KEY="facet_captures068"
MAX=3

def snapshot(a,root):
    if not isinstance(a,dict) or a.get("kind")!="research" or a.get("research_site") or a.get("research_direct") or a.get("research_provider061","web")!="web":return None
    q=refine.safe(a.get("research_query"))
    if not q or refine.safe(a.get("research_topic061",q))!=root or not (q==root or q.startswith(root+" ")):return None
    verified=audit._sources(a)
    if not verified or len(verified)>3 or any(not audit.quoted(row) for _,row,_ in verified):return None
    # Keep only observed body metadata; exclude prior result/goal/derived claims.
    rows=[{k:row[k] for k in ("kind","url","excerpts","citation_indexes","body_indexes","read_at_epoch_ms","source_dates065","source_identity065","links","internal_refs069") if k in row} for _,row,_ in verified]
    return {"kind":"research","research_query":q,"research_topic061":root,"sources":[row["url"] for row in rows],"read_sources":rows}

def carry(old,new,plan):
    if not plan or plan[2] is not None or not isinstance(old,dict) or old is new:return new
    root=plan[0];fresh=snapshot(new,root)
    if not fresh:return new
    recent=old.get(KEY,[])
    if not isinstance(recent,list):recent=[]
    seen={public_web.validate(u) for u in fresh["sources"]}
    kept=[]
    for a in [old,*recent[:MAX]]:
        saved=snapshot(a,root)
        if not saved:continue
        keys={public_web.validate(u) for u in saved["sources"]}
        # Never retain old capture of a URL read again, even if its body changed.
        if keys&seen:continue
        seen|=keys;kept.append(saved)
        if len(kept)==MAX:break
    if kept:new[KEY]=kept
    else:new.pop(KEY,None)
    return new

def restore(a,plan):
    if not plan or plan[2] is not None:return None
    hit=reuse.answer(a,plan)
    if hit is not None:return hit,a
    root=plan[0]
    if not snapshot(a,root):return None
    recent=a.get(KEY,[])
    if not isinstance(recent,list):return None
    for old in recent[:MAX]:
        saved=snapshot(old,root)
        if not saved:continue
        answer=reuse.answer(saved,plan)
        if answer:
            restored=more.anchor(saved["research_query"],saved["sources"],saved["read_sources"])
            restored["research_topic061"]=root
            return answer,carry(a,restored,plan)
    return None
