"""Conservative cross-context example feedback; tie-break only, never dispatch.
Only opaque verified lesson definition digests are retained, no query text.
"""
from collections import defaultdict
from agent import digest
import read_feedback067 as feedback
import intent_corrections066 as lessons
import intent_health067 as health
def cluster_digest(members):
    return digest("\n".join(members))
def groups(rows,known):
    by=defaultdict(list)
    for r in rows:by[r[3]].append(r[0])
    result={}
    for keys in by.values():
        if 2<=len(keys)<=3:
            ds=sorted(feedback.definition(known[k]) for k in keys)
            if len(set(ds))!=len(ds):continue
            for k in keys:result[k]=ds
    return result
def validate_members(members,known,key,exists,health_raw,project):
    """App-owned search anchor, exact lesson version already checked by caller.
    Revalidate each hashed member as a current, safe and available lesson.
    No raw search query was stored and no files are read here.
    """
    if not isinstance(members,list) or not 2<=len(members)<=3 or any(not feedback.sha(x) for x in members) or members!=sorted(set(members)):return None
    if key not in known or feedback.definition(known[key]) not in members:return None
    matches={feedback.definition(row):row for row in known.values() if feedback.definition(row) in members}
    if set(matches)!=set(members):return None
    for row in matches.values():
        try:
            if not lessons.phrase_ok(row[0]) or health.blocked(health_raw,project,row):return None
            _,fp,path=lessons.target(row[1])
            if fp!=row[2] or not exists(path):return None
        except (ValueError,OSError,TypeError,KeyError,UnicodeError):return None
    return cluster_digest(members)
def promotions(rows,known,project,ctx,raw,clock):
    """Only equal-score groups with 2+ independent verified accepts,
    no exact preference, contrary reject or competing positive evidence.
    Exact rejects continue to be handled by the existing rank/scope path.
    """
    if not feedback.sha(ctx):return set()
    gm=groups(rows,known);lookup={k:cluster_digest(v) for k,v in gm.items()};d=feedback.load(raw);chosen={}
    for k,c in lookup.items():
        df=feedback.definition(known[k])
        if feedback.preference(raw,project,ctx,df,clock):continue
        pos=set();neg=set()
        for v in d.values():
            if len(v)==7 and v[0]==project and v[2]==df and v[1]!=ctx and feedback.active(v,clock) and v[6]==c:
                (pos if v[3]=="accept" else neg).add(v[1])
        chosen[k]=(len(pos),len(neg))
    promote=set()
    for c in set(lookup.values()):
        keys=[k for k in lookup if lookup[k]==c]
        if len(keys)<2 or any(k not in chosen for k in keys):continue
        winners=[k for k in keys if chosen[k][0]>=2 and chosen[k][1]==0]
        if len(winners)==1 and all(chosen[k][0]==0 for k in keys if k!=winners[0]):promote.add(winners[0])
    return promote
