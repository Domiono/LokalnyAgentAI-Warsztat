"""Bounded pure numeric local helper composition; evaluate inline expressions, never import/execute."""
import hashlib,re,sqlite3
from pathlib import PurePosixPath
import diagnosis
from diagnosis_evidence065 import masked,tokens
from branch_guard066 import valid_tokens
from function_probe059 import Function,NAME,safe,require
from example_memory059 import (checked,key,digest,apply,request as case_request,KEY as SINGLE_KEY)
from example_repair059 import candidates,stored as single_stored,diverse
from python_local_import064 import check
from python_startup062 import STD
from project_audit052 import read_bytes,safe_label
from natural_chat import fold
from symptom_repair066 import request as symptom_request
import negative_lesson065 as negative
KEY="composed_math_cases066"
BAD="Nie potwierdziłem obsługiwanej lokalnej kompozycji funkcji. Potrzebuję jednego prostego return i 1–2 jawnych lokalnych importów funkcji. Nie uruchomiłem projektu."
STALE="Projekt, wywołania, pliki pomocnicze lub zapisane próby zmieniły się podczas kontroli. Ponów polecenie."
HOLD="Nie potwierdziłem jednej poprawki całego wywołania bez utraty zapisanych prób. Nie zmieniłem projektu."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
IMP=re.compile(r"from ("+ID+r"(?:\."+ID+r")*) import ("+ID+r")(?: as ("+ID+r"))?(?: *#.*)?")
RET=re.compile(r"([ \t]+return[ \t]+)(.+?)([ \t]*\r?\n?)")
def request(text):
    if not isinstance(text,str):return None
    pattern=r"(?iu)\btesty wywo(?:łań|lan|łan)\b"
    if not re.search(pattern,text):return None
    t=re.sub(pattern,"testy funkcji",text,count=1)
    r=case_request(t)
    if r is None:return None
    return r if r[0] in ("save","run","show","drop","help") else ("help",None,None)
def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else "{}"
def snapshot(chat):
    w=chat.s.w;listing=w.list_inventory();paths=set(listing["files"])
    selected=sorted(p for p in paths if p.endswith(".py"))
    if listing["truncated"] or len(selected)>40:raise ValueError(BAD)
    total=0;sources={};marks={}
    for p in selected:
        b=read_bytes(w,p);total+=len(b)
        if total>2_000_000:raise ValueError(BAD)
        sources[p]=b.decode("utf-8");marks[p]=hashlib.sha256(b).hexdigest()
    return listing,paths,sources,marks
def fresh(chat,project,listing,marks,raw,regular=None):
    w=chat.s.w
    if chat.project_key()!=project or listing!=w.list_inventory() or raw!=stored(chat) or regular is not None and regular!=single_stored(chat) or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
def module_path(module,paths,sources):
    top=module.split(".")[0]
    if top in STD:raise ValueError(BAD)
    rel=module.replace(".","/");options=[]
    for base in ("","src/"):
        p=base+rel+".py"
        if p not in paths:continue
        parent=PurePosixPath(p).parent
        root=PurePosixPath(base or ".")
        while parent!=root:
            init=str(parent/"__init__.py")
            if init not in sources or any(line.strip() and not line.lstrip().startswith("#") for line in sources[init].splitlines()):raise ValueError(BAD)
            parent=parent.parent
        if any(x.startswith(p[:-3]+"/") for x in paths):raise ValueError(BAD)
        options.append(p)
    if len(options)!=1:raise ValueError(BAD)
    return options[0]
def source_rows(source):
    check(source)
    return [s.rstrip("\r\n") for s in source.splitlines(keepends=True) if s.strip() and not s.lstrip().startswith("#")]
def simple(source):
    rows=source_rows(source)
    if len(rows)!=2:raise ValueError(BAD)
    f=Function("\n".join(rows),False)
    params=[p[0] for p in f.params]
    if f.fallback is not None or not valid_tokens(f.expr.tokens,set(params),False):raise ValueError(BAD)
    return f,params,rows
def expand(tokens_in,caller_params,helpers):
    out=[];used=set();i=0
    while i<len(tokens_in):
        token=tokens_in[i];i+=1
        if token not in helpers:
            out.append(token);continue
        path,params,helper=helpers[token]
        if i>=len(tokens_in) or tokens_in[i]!="(":raise ValueError(BAD)
        i+=1;args=[]
        for j in range(len(params)):
            if j:
                if i>=len(tokens_in) or tokens_in[i]!=",":raise ValueError(BAD)
                i+=1
            if i>=len(tokens_in):raise ValueError(BAD)
            arg=tokens_in[i];i+=1;parts=[arg]
            if arg=="-":
                if i>=len(tokens_in) or not tokens_in[i][0].isdigit():raise ValueError(BAD)
                parts.append(tokens_in[i]);i+=1
            elif arg not in caller_params and not arg[0].isdigit():raise ValueError(BAD)
            if not valid_tokens(parts,set(caller_params),False):raise ValueError(BAD)
            if arg not in caller_params and abs(float("".join(parts)))>1e12:raise ValueError(BAD)
            args.append(parts)
        if i>=len(tokens_in) or tokens_in[i]!=")":raise ValueError(BAD)
        i+=1;env=dict(zip(params,args));out.append("(")
        for t in helper:
            if t in env:out.extend(["("]+env[t]+[")"])
            else:out.append(t)
        out.append(")");used.add(path)
        if len(out)>100:raise ValueError(BAD)
    if len(out)>100 or not used or not valid_tokens(out,set(caller_params),False):raise ValueError(BAD)
    return out,used
def compose(entry,paths,sources,overlay=None):
    overlay=overlay or {};source=overlay.get(entry,sources[entry]);rows=source_rows(source)
    if len(rows) not in (3,4):raise ValueError(BAD)
    imports={};targets=set()
    f=Function("\n".join(rows[-2:]),False);params=[p[0] for p in f.params]
    if f.fallback is not None:raise ValueError(BAD)
    for row in rows[:-2]:
        m=IMP.fullmatch(row)
        if not m:raise ValueError(BAD)
        alias=m[3] or m[2];path=module_path(m[1],paths,sources)
        if path==entry or alias in imports or alias in params or path in targets:raise ValueError(BAD)
        helper,hparams,_=simple(overlay.get(path,sources[path]))
        if helper.name!=m[2]:raise ValueError(BAD)
        targets.add(path);imports[alias]=(path,hparams,helper.expr.tokens)
    expanded,used=expand(f.expr.tokens,params,imports)
    synthetic=rows[-2]+"\n    return "+" ".join(expanded)+"\n"
    # Independent existing numeric evaluator, never importing actual project code.
    Function(synthetic,False)
    return synthetic,used
def command(chat,req):
    mode,path,examples=req
    if mode=="help":return "Podaj „Zapisz testy wywołań w main.py dla 10 i 2 wynik 27”."
    try:
        project=chat.project_key();raw=stored(chat)
        if mode in ("drop","show"):
            answer,value=apply(raw,project,mode,path,examples,None)
            if chat.project_key()!=project or raw!=stored(chat):return STALE
        else:
            listing,paths,sources,marks=snapshot(chat);source,_=compose(path,paths,sources)
            answer,value=apply(raw,project,mode,path,examples,source)
            fresh(chat,project,listing,marks,raw)
        if value is not None:
            with chat.db:
                chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
                if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,KEY,raw)).rowcount!=1:return STALE
        return "Testy wywołań lokalnych. "+answer
    except RuntimeError:return STALE
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,ArithmeticError,RecursionError,sqlite3.Error,SyntaxError):return BAD
def metrics(raw,project,path,source):
    out={};apply(raw,project,"patch",path,None,source,metrics=out)
    if not out:raise ValueError(BAD)
    return out
def candidate_edits(path,source):
    rows=source.splitlines(keepends=True);found=[(i,m) for i,row in enumerate(rows) if (m:=RET.fullmatch(row))]
    if len(found)!=1:raise ValueError(BAD)
    i,m=found[0];result=[]
    for expr in candidates(m[2]):
        result.append("".join(rows[:i]+[m[1]+expr+m[3]]+rows[i+1:]))
    return result
def scan(chat,text):
    project=chat.project_key();raw=stored(chat);data=checked(raw)
    if not data:return None
    regular=single_stored(chat);regdata=checked(regular);listing,paths,sources,marks=snapshot(chat)
    selected=[p for p in sources if safe(p) and key(project,p) in data]
    if len(selected)>12:return None
    facts=diagnosis.rank_sources(list(sources),sources.__getitem__,text);terms=set(facts["terms"])
    if facts["limited"]:return None
    ranked={r["path"]:r for r in facts["candidates"]};baseline={};related=[];unverified=False;related_unknown=False
    for p in selected:
        matched=set().union(*(tokens(line)&terms for line in masked(sources[p],".py")))
        relevance=bool(matched or ranked.get(p,{}).get("dependencies"))
        try:
            synthetic,used=compose(p,paths,sources);a=metrics(raw,project,p,synthetic);baseline[p]=(a,used)
        except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError,SyntaxError):
            unverified=True;related_unknown|=relevance;continue
        if relevance and a["passed"]<a["count"]:related.append(p)
    if not related and not related_unknown:return None
    fresh(chat,project,listing,marks,raw,regular)
    if related_unknown:return HOLD,None,None,None
    if len(related)!=1 or unverified:return HOLD,None,None,None
    entry=related[0];a,used=baseline[entry]
    rows=data[key(project,entry)][1]
    from example_memory059 import numbers
    if not diverse([numbers(row) for row in rows]):return "Potrzebuję co najmniej trzech zróżnicowanych oczekiwanych wyników wywołania.",None,None,None
    winners=[];n=0
    for helper in sorted(used):
        original=sources[helper];tested=key(project,helper) in regdata
        try:edits=candidate_edits(helper,original)
        except ValueError:continue
        for new in edits:
            n+=1
            if n>64:return HOLD,None,None,None
            overlay={helper:new}
            try:
                if tested:
                    h=metrics(regular,project,helper,new)
                    if h["passed"]!=h["count"]:continue
                else:h=None
                for p,(before,_) in baseline.items():
                    composed,_=compose(p,paths,sources,overlay);after=metrics(raw,project,p,composed)
                    if after["count"]!=before["count"] or before["mask"]&~after["mask"] or p==entry and after["passed"]!=after["count"]:break
                else:winners.append((helper,new,h))
            except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError,SyntaxError):continue
    fresh(chat,project,listing,marks,raw,regular)
    if len(winners)!=1:return HOLD,None,None,None
    helper,new,h=winners[0]
    marker={"project":project,"task":text,"entry":entry,"helper":helper,"files":marks,"inventory":digest(str(listing)),"composed":digest(raw),"regular":digest(regular),"new":digest(new)}
    extra=f" Próby samego pliku pomocniczego po zmianie {h['passed']}/{h['count']}." if h else " Brak osobnych zapisanych prób pliku pomocniczego."
    return f"Wywołanie {safe_label(entry)}: przed {a['passed']}/{a['count']}, po propozycji {a['count']}/{a['count']}. Jedyna poprawka w {safe_label(helper)}.{extra} Nie utraciłem żadnej zaliczonej zapisanej próby pozostałych wywołań. Zatwierdź zapis; projektu nie uruchomiłem.",helper,new,marker
def handle(chat,text):
    w=chat.s.w
    if w.pending or w.groups or not symptom_request(text):return None
    found=None
    try:
        found=scan(chat,text)
        if found is None:return None
        answer,p,new,marker=found
        if new is None:return answer
        old=read_bytes(w,p)
        if negative.blocked(chat,marker["project"],p,old.decode("utf-8"),new):return negative.BLOCK
        if hashlib.sha256(old).hexdigest()!=marker["files"][p]:raise RuntimeError(STALE)
        k=w.propose(p,new,expected=digest(old.decode("utf-8").replace("\r\n","\n").replace("\r","\n")))["proposal"]
        try:
            if scan(chat,text)!=found:raise RuntimeError(STALE)
            if negative.blocked(chat,marker["project"],p,old.decode("utf-8"),new):raise RuntimeError(STALE)
        except Exception:
            w.pending.pop(k,None);raise
        w.pending[k].update(exact_old=digest(old.decode("utf-8")),composition066=marker)
        return answer
    except negative.Unavailable:return negative.UNAVAILABLE
    except RuntimeError:return STALE
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,ArithmeticError,RecursionError,sqlite3.Error,SyntaxError):return HOLD if found else None
def verify(chat,row):
    marker=row.get("composition066")
    if marker is None:return
    try:
        result=scan(chat,marker["task"])
        if result is None or result[3]!=marker or result[1]!=row.get("path") or result[2]!=row.get("text"):raise ValueError(STALE)
        if negative.blocked(chat,marker["project"],row["path"],read_bytes(chat.s.w,row["path"]).decode("utf-8"),row["text"]):raise ValueError(negative.BLOCK)
    except negative.Unavailable as exc:raise ValueError(negative.UNAVAILABLE) from exc
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,ArithmeticError,RuntimeError,RecursionError,SyntaxError,sqlite3.Error) as exc:raise ValueError(str(exc) if str(exc)==negative.BLOCK else STALE) from exc
