"""One to three pure numeric local declarations followed by return."""
import re
from branch_guard066 import NAME
PY_ASSIGN=re.compile(r"([ \t]+)("+NAME+r")[ \t]*=[ \t]*(.+)")
GD_ASSIGN=re.compile(r"([ \t]+)var[ \t]+("+NAME+r")(?:[ \t]*:[ \t]*(int|float)[ \t]*=|[ \t]*:=|[ \t]*=)[ \t]*(.+)")
RETURN=re.compile(r"([ \t]+)return[ \t]+(.+)")
def parse(rows,gd):
    if not 3<=len(rows)<=5:return None
    pattern=GD_ASSIGN if gd else PY_ASSIGN
    result=[]
    ret=RETURN.fullmatch(rows[-1])
    if not ret or len(set(ret[1]))!=1:return None
    for row in rows[1:-1]:
        m=pattern.fullmatch(row)
        if not m or m[1]!=ret[1]:return None
        name,kind,expr=(m[2],m[3],m[4]) if gd else (m[2],None,m[3])
        result.append((name,kind,expr))
    return result,ret[2]
def candidates(source,gd,mutate):
    lines=source.splitlines(keepends=True)
    pattern=GD_ASSIGN if gd else PY_ASSIGN
    out=[]
    for i,line in enumerate(lines):
        body=line.rstrip("\r\n")
        m=pattern.fullmatch(body)
        exprindex=(4 if gd else 3) if m else None
        if not m:
            m=RETURN.fullmatch(body);exprindex=2
        if not m:continue
        try:variants=list(mutate(m[exprindex]))
        except ValueError:continue
        for variant in variants:
            row=line[:m.start(exprindex)]+variant+line[m.end(exprindex):]
            out.append((i,"".join(lines[:i]+[row]+lines[i+1:])))
            if len(out)>64:raise ValueError("limit wariantów")
    return out
