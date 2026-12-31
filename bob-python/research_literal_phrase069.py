"""Preserve user-quoted literal phrases, independently verify contiguous source text.
No inferred paraphrase, accent deletion, word reordering, or cross-paragraph join.
"""
import re,unicodedata
from public_web import fold
OPEN={'"':'"','„':'”','“':'”','«':'»'}
MARKS=set(OPEN)|set(OPEN.values())
def spans(text):
    if not isinstance(text,str):return None
    out=[];start=None;closer=None
    for i,c in enumerate(text):
        if start is None:
            if c in OPEN:start=i;closer=OPEN[c]
            elif c in MARKS:return None
        elif c==closer:
            value=" ".join(text[start+1:i].split())
            if not 2<=len(value)<=120 or not any(x.isalnum() for x in value) or any(x in "|<>\\\\" or ord(x)<32 for x in value):return None
            out.append((start,i+1,value));start=None
            if len(out)>3:return None
        elif c in MARKS:return None
    return out if start is None else None
def requested(text):return isinstance(text,str) and any(c in MARKS for c in text)
def restore(query,original):
    if not requested(query):return None if requested(original) else query
    target=spans(query);raw=spans(original)
    if target is None or raw is None or len(target)!=len(raw) or any(fold(x[2])!=fold(y[2]) for x,y in zip(target,raw)):return None
    for (a,b,_),(_,_,v) in reversed(list(zip(target,raw))):
        query=query[:a]+'"'+v+'"'+query[b:]
    return query
def normalize(text):return unicodedata.normalize("NFC"," ".join(text.split())).lower()
def constraints(q):
    parts=spans(q)
    return None if parts is None else [normalize(p[2]) for p in parts]
def permits(text,phrases):
    if phrases is None:return False
    if not phrases:return True
    value=normalize(text)
    for p in phrases:
        boundary=lambda c:c.isalnum() or c=="_"
        pattern=(r"(?<!\w)" if boundary(p[0]) else "")+re.escape(p)+(r"(?!\w)" if boundary(p[-1]) else "")
        if not re.search(pattern,value):return False
    return True
