"""Audit where full query words occur, without combining disconnected propositions."""
import goal_contract068 as contract, research_audit059 as audit, research_numbers066 as numbers
import page_evidence,section_evidence066
def assess(rows,q):
    keys=page_evidence.local_keys(q);nums=numbers.constraints(q)
    if not rows or len(rows)>3 or not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return None,""
    covered=set();sources=[];context=[]
    for i,(_,row,parts) in enumerate(rows,1):
        hits=[(found,score,v) for found,score,v in page_evidence.matches(parts,keys) if numbers.permits(v,nums)]
        found=set().union(*(h[0] for h in hits)) if hits else set()
        covered|=found
        if hits:
            sources.append({"source":i,"terms":sorted(found),"best_terms":sorted(hits[0][0]),"best_digest":contract.digest(hits[0][2])})
        if not section_evidence066.saved_label(row):continue
        c=row["section_context066"];h=c["heading"];b=row["excerpts"][c["body_index"]]
        if b not in parts or not numbers.permits(b,nums):continue
        def matched(v):
            m=page_evidence.matches([v],keys)
            return m[0][0] if m else set()
        hk,bk=matched(h),matched(b)
        if hk|bk!=keys or not hk-bk or not bk-hk:continue
        context.append({"source":i,"heading_digest":contract.digest(h),"body_digest":contract.digest(b),"heading_terms":sorted(hk-bk),"body_terms":sorted(bk)})
    if not sources and not context:return None,""
    if not context and any(set(x["best_terms"])==keys for x in sources):return None,""
    data={"terms":sorted(keys),"missing_body_terms":sorted(keys-covered),"contextual_sources":context,"body_sources":sources}
    out=[]
    if context:out.append("Dopasowanie z kontekstem sekcji (nagłówek + cytat, nie sam cytat): "+", ".join(f"[S{x['source']}]" for x in context)+".")
    if not any(set(x["best_terms"])==keys for x in sources):
        if covered==keys:out.append("Wszystkie hasła występują w różnych fragmentach, ale żaden sam nie obejmuje całego pytania; nie łączę ich w jeden fakt.")
        else:out.append("W odczytanych akapitach brakuje haseł: "+", ".join(sorted(keys-covered))+".")
    return data,"\n".join(out)
