"""Read-only narrow cross-file call contracts, matching Android static subset.
Existing host-scope inventory, native handle snapshot, existing diagnosis rank and no writes.
Desktop additionally parses via local stdlib AST (never executes project sources).
"""
import ast,hashlib,keyword,os,re
import diagnosis
from python_local_import064 import check
from python_call_audit064 import DEF,CALL,PARAM,KEY,ID,split
from helper_composition066 import IMP,module_path
import snapshot070,snapshot_windows070
TITLE="Powiązane wywołania Python (kontrola statyczna)"
FILE=re.compile(r"(?:src/)?"+ID+r"\.py")
LITERAL=re.compile(r"""(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,9})?|True|False|None|'[^'\\\r\n]*'|"[^"\\\r\n]*" """.rstrip())
def need(ok):
    if not ok: raise ValueError("unsupported")
def name(s):return bool(s and re.fullmatch(ID,s) and not keyword.iskeyword(s) and not s.startswith("__"))
def literal(s):return len(s)<=128 and LITERAL.fullmatch(s) is not None
def eligible(paths):
    py=[p for p in paths if p.lower().endswith(".py")]
    return 3<=len(py)<=8 and len({p.lower() for p in py})==len(py) and all(FILE.fullmatch(p) and not diagnosis.is_test(p) for p in py) and len({p.startswith("src/") for p in py})==1
def inspect(sources):
    try:
        need(eligible(sources))
        rows={};providers={}
        for p,body in sorted(sources.items()):
            need(len(body)<=16000 and "\t" not in body and name(p.rsplit("/",1)[-1][:-3]))
            tree=check(body) # actual AST syntax on desktop, no execution
            lines=[(i,r) for i,r in enumerate(body.split("\n"),1) if r.strip() and not r.lstrip().startswith("#")]
            lines=[(i,r.removesuffix("\r")) for i,r in lines]
            need(1<=len(lines)<=200);rows[p]=lines
            if lines[0][1].startswith("def "):
                defs={};need(len(lines)%2==0 and len(tree.body)==len(lines)//2)
                for j in range(0,len(lines),2):
                    i,header=lines[j];_,ret=lines[j+1];m=DEF.fullmatch(header)
                    need(m and name(m[1]) and m[1] not in defs and re.fullmatch("    return [^;]+",ret) and "#" not in ret)
                    fields=split(m[2]);need(fields is not None);params=[];defaults=set()
                    for f in fields:
                        a=PARAM.fullmatch(f);need(a and name(a[1]) and a[1] not in params);params.append(a[1])
                        if a[2] is None:need(not defaults)
                        else:need(literal(a[2]));defaults.add(a[1])
                    node=tree.body[j//2];need(isinstance(node,ast.FunctionDef) and len(node.body)==1 and isinstance(node.body[0],ast.Return) and not node.decorator_list)
                    defs[m[1]]=(p,i,m[1],params,defaults)
                providers[p]=defs
        calls=[]
        for path,lines in rows.items():
            if path in providers:continue
            imports={};count=0;locals_seen=set();row_idx=0
            while row_idx<len(lines):
                i,raw=lines[row_idx];row_idx+=1
                m=IMP.fullmatch(raw)
                if m:
                    need(not count and name(m[1]) and name(m[2]));alias=m[3] or m[2];need(name(alias) and alias not in imports)
                    target=module_path(m[1],sources.keys(),sources);need(target in providers and m[2] in providers[target]);imports[alias]=providers[target][m[2]];continue
                args_scope=set();expression=raw
                if raw.startswith("def "):
                    need(row_idx<len(lines));head=DEF.fullmatch(raw);need(head and name(head[1]) and head[1] not in imports and head[1] not in locals_seen)
                    locals_seen.add(head[1]);fields=split(head[2]);need(fields is not None);default_seen=False
                    for field in fields:
                        a=PARAM.fullmatch(field);need(a and name(a[1]) and a[1] not in args_scope and a[1] not in imports)
                        args_scope.add(a[1])
                        if a[2] is None:need(not default_seen)
                        else:need(literal(a[2]));default_seen=True
                    i,raw=lines[row_idx];row_idx+=1
                    need(re.fullmatch("    return [^;]+",raw) and "#" not in raw);expression=raw[len("    return "):]
                m=CALL.fullmatch(expression);need(m and m[2] in imports)
                if m[1] is not None:
                    need(expression==raw and name(m[1]) and m[1] not in imports and m[1] not in locals_seen);locals_seen.add(m[1])
                target,decl,fn,params,defaults=imports[m[2]];args=split(m[3]);need(args is not None);names=[];values=[]
                for arg in args:
                    k=KEY.fullmatch(arg)
                    if k:need(name(k[1]) and k[1] not in names and (literal(k[2]) or k[2] in args_scope));names.append(k[1]);values.append(k[2])
                    else:need(literal(arg) or arg in args_scope);names.append(None);values.append(arg)
                calls.append(dict(path=path,line=i,target=target,decl=decl,fn=fn,alias=m[2],raw=raw,params=params,defaults=defaults,names=names,values=values,issues=bind(names,params,defaults)))
                count+=1;need(count<=8 and len(calls)<=64)
            need(count>0)
        need(calls);return calls
    except (ValueError,TypeError,KeyError,SyntaxError,RecursionError):return None
def bind(names,params,defaults):
    issues=[];used=set();pos=0;named=False
    for name in names:
        if name is None:
            need(not named)
            if pos>=len(params):issues.append("too_many_positional")
            else:used.add(params[pos]);pos+=1
        else:
            named=True
            if name not in params:issues.append("unexpected:"+name)
            elif name in used:issues.append("duplicate:"+name)
            else:used.add(name)
    issues.extend("missing:"+p for p in params if p not in used and p not in defaults)
    return issues
def issue(s):
    if s.startswith("unexpected:"):return "nieznany argument "+s[11:]
    if s.startswith("missing:"):return "brakuje argumentu "+s[8:]
    if s.startswith("duplicate:"):return "powtórzony argument "+s[10:]
    return "za dużo argumentów pozycyjnych"
def unique(c):
    bad=[i[11:] for i in c["issues"] if i.startswith("unexpected:")]
    if len(bad)!=1:return None
    old=bad[0];names=c["names"]
    at=names.index(old);options=[]
    for p in c["params"]:
        if p in names:continue
        proposed=names[:];proposed[at]=p
        if not bind(proposed,c["params"],c["defaults"]):options.append(p)
    if len(options)!=1:return None
    positions=list(re.finditer(r"\b"+re.escape(old)+r"(?=\s*=)",c["raw"]))
    if len(positions)!=1:return None
    return old,options[0],positions[0].start()
def report(goal,sources,allow,*,whole=False):
    calls=inspect(sources)
    if calls is None:return None
    all_faults=[c for c in calls if c["issues"]]
    if not all_faults:
        if whole:return f"{TITLE}. Sprawdziłem {len(calls)} prostych wywołań w widocznym zakresie. Nie wykryłem konfliktu argumentów. Nie uruchomiłem kodu ani nie zmieniłem projektu."
        return None
    relevant=set()
    if not whole:
        rank=diagnosis.rank_sources(list(sources),sources.__getitem__,goal)
        relevant={r["path"] for r in rank["candidates"] if r["score"]>=5}
        if rank["limited"] or not relevant:return None
    faults=[c for c in all_faults if whole or c["path"] in relevant or c["target"] in relevant]
    if not 1<=len(faults)<=8:return None
    out=[f"{TITLE}. Błędne wiązania argumentów w sprawdzonym zakresie: {len(faults)}."]
    for c in faults:out.append(f"{c['path']}:{c['line']} → {c['target']}:{c['decl']} ({c['alias']} → {c['fn']}): "+"; ".join(issue(x) for x in c["issues"])+".")
    if allow:
        overlay={};changes=[];ok=len(faults)==len(all_faults) and len(faults)<=4
        if ok:
            for c in faults:
                choice=unique(c)
                if choice is None:ok=False;break
                old,new,start=choice
                lines=overlay.setdefault(c["path"],sources[c["path"]].splitlines(keepends=True))
                raw=lines[c["line"]-1]
                if not raw.startswith(c["raw"]):ok=False;break
                lines[c["line"]-1]=raw[:start]+new+raw[start+len(old):]
                changes.append(f"{c['path']}:{c['line']} — {old} → {new}")
        if ok:
            candidate={**sources,**{p:"".join(lines) for p,lines in overlay.items()}}
            after=inspect(candidate)
            # All call identities and literal values remain exactly the same.
            fields=("path","line","target","decl","fn","alias","values")
            ok=after is not None and len(after)==len(calls) and not any(c["issues"] for c in after) and all(all(x[k]==y[k] for k in fields) for x,y in zip(calls,after))
            if ok:out.extend(["Kandydat do oceny (bez zapisu): ",*changes,f"Wiązania błędne: {len(all_faults)} → 0. Jedyna sprawdzona zmiana nazw argumentów w tym ograniczonym zakresie; nie potwierdza zamiaru ani działania programu."])
        if not ok:out.append("Nie ma jednej potwierdzonej zmiany nazw argumentów. Nie przygotowałem kandydata.")
    out.append("Potwierdziłem konflikt argumentów w tym prostym zapisie, nie przyczynę całej awarii. Nie uruchomiłem kodu ani nie zmieniłem projektu. To kontrola jawnych importów i prostych wywołań, nie pełny parser Pythona.")
    result="\n".join(out)
    return result if len(result)<=1800 else None
def scan(chat,goal,allow,inv,*,whole=False):
    """Reuse selected State root and bounded native handle readers; no fallback for newly observed stale evidence."""
    w=chat.s.w;project=chat.project_key()
    if inv["truncated"] or not eligible(inv["files"]):return None
    reader=snapshot_windows070.permitted if os.name=="nt" else snapshot070.permitted
    root=w.root;marks={};sources={};total=0
    try:
        for path in sorted(p for p in inv["files"] if p.endswith(".py")):
            raw,sha=reader(root,path,limit=16000);total+=len(raw);need(total<=128000)
            sources[path]=raw.decode("utf8");marks[path]=sha
    except (ValueError,OSError,UnicodeError):raise RuntimeError("unverified local call snapshot")
    answer=report(goal,sources,allow,whole=whole)
    if answer is None:return None
    try:
        need(chat.s.w is w and chat.project_key()==project and w.list_inventory()==inv)
        for path,sha in marks.items():need(reader(root,path,limit=16000)[1]==sha)
        need(chat.s.w is w and chat.project_key()==project and w.list_inventory()==inv)
    except (ValueError,OSError):raise RuntimeError("stale call contract")
    return answer,None,None,None,hashlib.sha256(str(inv).encode()).hexdigest(),marks

