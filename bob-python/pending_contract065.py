"""Read-only cross-module contract check of staged Python changes.

Uses the existing bounded lexical call auditor; checks explicit public module-level
calls, not arbitrary execution. Only flat modules and direct simple imports.
"""
import re,hashlib
from natural_chat import fold
from project_audit052 import read_bytes
from agent import digest
from function_probe059 import fresh
from python_call_audit064 import logical,split,DEF,PARAM,KEY,ID
from python_lexical063 import scan
BAD="Nie potwierdziłem wpływu poprawki na inne pliki. Potrzebuję jednej oczekującej poprawki istniejącego, płaskiego modułu Python."
STALE="Plik, lista plików lub propozycja zmieniły się podczas kontroli. Powtórz sprawdzenie."
MOD=re.compile(ID+r"\.py")
FROM=re.compile(r"from ("+ID+r") import (.+)")
IMPORT=re.compile(r"import ("+ID+r")(?: as ("+ID+r"))?")
NAME=re.compile(r"("+ID+r")(?: as ("+ID+r"))?")
CALL=re.compile(r"(?:"+ID+r"\s*=\s*)?("+ID+r"(?:\."+ID+r")?)\s*\((.*)\)")
LIMIT=40
def request(t):
    return " ".join(fold(t).split()).rstrip(" .!?") in {
        "sprawdz wplyw poprawki na inne pliki","czy poprawka zepsuje inne pliki",
        "sprawdz czy ta poprawka zepsuje inne pliki","sprawdz zaleznosci przed zapisem",
        "sprawdz zgodnosc poprawki z wywolaniami"}
def rows(s):
    if (scan(s)[0]!="ok" or any(x in s for x in ('"""',"'''","\\\n","\\\r","\ufeff"))):
        return None
    return logical(s)
def signatures(seq):
    # Unknown constructs or reassignment can hide exports; report candidates only.
    out={};decor=False
    for _,t in seq:
        if t.startswith("@"):decor=True;continue
        m=DEF.fullmatch(t)
        if m and not decor:
            fields=split(m[2]);params=[];optional=set()
            if fields is not None:
                for x in fields:
                    p=PARAM.fullmatch(x)
                    if not p or p[1] in params or (optional and p[2] is None) or re.search(r"\blambda\b",x):break
                    params.append(p[1])
                    if p[2] is not None:optional.add(p[1])
                else:
                    if m[1] not in out:out[m[1]]=(tuple(params),frozenset(optional))
                    else:out[m[1]]=None
        decor=False
    return {k:v for k,v in out.items() if v is not None}
def accepts(sig,args):
    if args is None or any(x.startswith("*") or re.search(r"\b(?:lambda|for)\b",x) for x in args):return None
    params,optional=sig;used=set();pos=0;keyword=False
    for x in args:
        m=KEY.fullmatch(x)
        if m:
            keyword=True;v=m[1]
            if v not in params or v in used:return False
            used.add(v)
        else:
            if keyword:return None
            if pos>=len(params):return False
            used.add(params[pos]);pos+=1
    return not (set(params)-used-optional)
def inspect(module,old,new,callers,partial=False):
    a,b=rows(old),rows(new)
    if a is None or b is None:raise ValueError(BAD)
    before,after=signatures(a),signatures(b)
    changed={n for n in before if before[n]!=after.get(n)}
    issues=[];checked=0
    for path,source in callers:
        seq=rows(source)
        if seq is None:partial=True;continue
        aliases={}
        for line,t in seq:
            m=FROM.fullmatch(t)
            if m and m[1]==module:
                for x in split(m[2]) or []:
                    nam=NAME.fullmatch(x)
                    if not nam:partial=True;continue
                    n=nam[1];alias=nam[2] or n
                    aliases[alias]=n
                    if n in changed and n not in after:
                        issues.append(f"{path}:{line} — import {n}: brak tej samej jawnej sygnatury w propozycji.")
                continue
            m=IMPORT.fullmatch(t)
            if m and m[1]==module:
                aliases[m[2] or module]=None;continue
            call=CALL.fullmatch(t)
            if call:
                token=call[1];head,_,tail=token.partition(".");n=aliases.get(head)
                if tail:n=tail if head in aliases and n is None else None
                if n in changed:
                    if n not in after:
                        checked+=1
                        if tail:issues.append(f"{path}:{line} — {n}: brak tej samej jawnej sygnatury w propozycji.")
                    else:
                        args=split(call[2]);x,y=accepts(before[n],args),accepts(after[n],args)
                        if x is None or y is None:partial=True
                        else:
                            checked+=1
                            if x and not y:issues.append(f"{path}:{line} — {n}: wywołanie pasowało przed, nie pasuje po.")
                # Assignment may shadow an imported alias.
                ass=re.match(r"("+ID+r")\s*=",t)
                if ass:aliases.pop(ass[1],None)
                continue
            # Deliberately discard alias state across any unmodelled statement.
            if aliases:partial=True;aliases.clear()
    out=[f"Wpływ poprawki {module}.py: zmienione jawne sygnatury {len(changed)}; sprawdzone wywołania {checked}; kandydaci na regresje {len(issues)}."]
    out+=issues[:10]
    if issues:out.append("Nie zalecam zapisu bez sprawdzenia tych zależności.")
    if partial or len(issues)>10:out.append("Zakres niepełny: pominięte nieobsługiwane konstrukcje lub limit.")
    out.append("To kontrola jawnych importów i prostych wywołań na poziomie modułu; nie dowód działania, nie analizuje wnętrza funkcji ani importów dynamicznych. Nie uruchomiłem kodu i nie zapisałem poprawki.")
    return "\n".join(out)
def run(chat):
    w=chat.s.w
    if len(w.pending)!=1 or w.groups:return BAD
    draft=next(iter(w.pending.values()));path=draft["path"]
    if not MOD.fullmatch(path) or draft.get("old") is None or draft.get("undo"):return BAD
    try:
        project=chat.project_key()
        if not fresh(w,draft):return STALE
        raw=read_bytes(w,path);new=draft["text"];inventory=w.list_inventory()
        files=sorted(p for p in inventory["files"] if MOD.fullmatch(p) and p!=path)
        selected={};partial=inventory["truncated"] or len(files)>LIMIT
        total=0
        for p in files[:LIMIT]:
            data=read_bytes(w,p)
            if total+len(data)>2_000_000:partial=True;break
            total+=len(data);selected[p]=data
        answer=inspect(path[:-3],raw.decode("utf-8"),new,[(p,b.decode("utf-8")) for p,b in selected.items()],partial)
        if (chat.project_key()!=project or len(w.pending)!=1 or w.groups or next(iter(w.pending.values())) is not draft
            or not fresh(w,draft) or draft["text"]!=new or read_bytes(w,path)!=raw or w.list_inventory()!=inventory
            or any(read_bytes(w,p)!=b for p,b in selected.items())):return STALE
        return answer
    except (ValueError,TypeError,OSError,UnicodeError,KeyError):return BAD
