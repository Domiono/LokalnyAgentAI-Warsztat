"""Declared provenance is a prioritization signal, never proof of independence.
Do not discard observed contradictory comparable numbers from a related page.
"""
import public_web,source_identity065 as identity,page_evidence,research_numbers066 as numbers,research_checks059 as checks,research_audit059 as audit
def keys(row):
    fields=row.get("source_identity065")
    canonical=identity.single(fields,"canonical");publisher=identity.single(fields,"site_name")
    return (public_web.validate(canonical) if canonical else None,public_web.fold(publisher) if publisher else None)
def related(row,retained):
    x=keys(row)
    for old in retained:
        y=keys(old)
        if any(a is not None and a==b for a,b in zip(x,y)):return True
    return False
def contrary(body,retained,q):
    wanted=page_evidence.local_keys(q);required=numbers.constraints(q)
    def measured(parts):
        for found,_,v in page_evidence.matches(parts,wanted):
            if found!=wanted or not numbers.permits(v,required):continue
            m=checks._measure(v) if checks._quote(v) else None
            if m:yield m,v
    prior=[m for row in retained for m,_ in measured(audit.passages(row))]
    for m,v in measured(body):
        if any(m[0]==old[0] and m[1]!=old[1] for old in prior):return v
    return None
