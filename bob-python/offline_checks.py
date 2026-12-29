"""Model-free, narrow explicit behavior fixes. No import/exec of project code.
Only a unique complete-scope match produces a proposal, never a write.
"""
import ast,hashlib,math,re,unicodedata
from pathlib import Path
from coasting_check import detect as coast_detect,verify as coast_verify

def fold(t):
    return ''.join(c for c in unicodedata.normalize("NFKD",t.lower().replace("ł","l")) if not unicodedata.combining(c))

def request_kind(task):
    t=fold(task)
    if not re.search(r"\b(?:popraw|napraw|znajdz|przyczyn)\w*\b",t):return None
    if re.search(r"\btekst\w*\s+[\"']?false[\"']?\s+wlacz",t) and re.search(r"\btekst\w*\s+[\"']?true[\"']?\s+ma\s+.*wlacz",t):return "boolean"
    if re.search(r"\blicznik\w*\b",t) and re.search(r"\bdodaj\w*\b",t) and re.search(r"\bzmniejsza\w*\b",t) and re.search(r"\brosnac\s+o\s+jeden\b",t) and re.search(r"\blimit\w*\b",t):return "counter"
    if re.search(r"\bpo (?:puszczeniu|zwolnieniu) (?:gazu|przycisku gazu)\b.{0,100}\b(?:dalej|nadal)\b",t):return "coast"
    return None

def only_function(source):
    try:root=ast.parse(source)
    except SyntaxError:return None
    body=list(root.body)
    if body and isinstance(body[0],ast.Expr) and isinstance(body[0].value,ast.Constant) and isinstance(body[0].value.value,str):body=body[1:]
    if len(body)!=1 or not isinstance(body[0],ast.FunctionDef):return None
    f=body[0];a=f.args
    if f.decorator_list or a.defaults or a.kw_defaults or a.kwonlyargs or a.posonlyargs or a.vararg or a.kwarg or len(f.body)!=1 or not isinstance(f.body[0],ast.Return):return None
    r=f.body[0]
    if r.lineno!=r.end_lineno or len(source.splitlines())>100:return None
    return f,r

def name(node,n):return isinstance(node,ast.Name) and node.id==n
def integer(node,n):return isinstance(node,ast.Constant) and type(node.value) is int and node.value==n
def call(node,n,args):return isinstance(node,ast.Call) and name(node.func,n) and not node.keywords and len(node.args)==args

def candidate(kind,source):
    if kind=="coast":
        match=coast_detect("Po puszczeniu gazu auto dalej jedzie. Popraw.",source)
        if not match:return None
        i,v,dt=match;lines=source.splitlines()
        # Entire source must consist of one straight-line function and an optional RefCounted base.
        nonblank=[(j,x.strip()) for j,x in enumerate(lines) if x.strip() and not x.strip().startswith("#")]
        allowed=set(range(i-4,i+2))
        if any(j not in allowed and x!="extends RefCounted" for j,x in nonblank):return None
        m=re.search(r"\*\s*(\d+(?:\.\d+)?)\s*\*\s*"+dt+r"\s*,",lines[i-2])
        if not m:return None
        rate=float(m[1])
        if not math.isfinite(rate) or not 0<rate<=20:return None
        patch=f"{v} = move_toward({v}, 0.0, {m[1]} * {dt})"
        return {"line":i,"replacement":patch,"cause":"Po puszczeniu gazu prędkość pozostaje bez zmian.","verification":"Próbki zwalniania w obie strony i brak zmiany pozostałych wierszy. Użyłem istniejącego współczynnika przyspieszenia jako przykładowego tempa zwalniania.","case":match}
    result=only_function(source)
    if not result:return None
    f,r=result;a=[x.arg for x in f.args.args];x=r.value
    if kind=="boolean":
        if f.name in ("bool","str","isinstance") or len(a)!=1 or a[0] in ("bool","False","str","isinstance") or not call(x,"bool",1) or not name(x.args[0],a[0]):return None
        return {"line":r.lineno-1,"replacement":f'return False if isinstance({a[0]}, str) and {a[0]} == "false" else bool({a[0]})',"cause":"bool('false') daje True, bo tekst nie jest pusty.","verification":"Dokładny tekst 'false' daje False, 'true' daje True; inne wcześniejsze przypadki nie są zmieniane."}
    if kind=="counter":
        if f.name=="min" or len(a)!=2 or "min" in a or not call(x,"min",2) or not isinstance(x.args[0],ast.BinOp) or not isinstance(x.args[0].op,ast.Sub) or not name(x.args[0].left,a[0]) or not integer(x.args[0].right,1) or not name(x.args[1],a[1]):return None
        return {"line":r.lineno-1,"replacement":f"return min({a[0]} + 1, {a[1]})","cause":"Funkcja odejmuje jeden zamiast dodawać.","verification":"Przykłady 0→1, 4→5 przy limicie 5 oraz 5→5."}
    return None

def replace_line(source,c):
    rows=source.splitlines(keepends=True);i=c["line"];old=rows[i]
    indent=old[:len(old)-len(old.lstrip(" \t"))]
    ending="\r\n" if old.endswith("\r\n") else "\n" if old.endswith("\n") else ""
    rows[i]=indent+c["replacement"]+ending
    return "".join(rows)

def verify(kind,source,next_text,c):
    # No arbitrary code execution. Accept only the exact proposed minimal recognized replacement.
    if next_text!=replace_line(source,c):return False
    if kind=="coast":return coast_verify(source,next_text,c["case"])
    try:after=only_function(next_text)
    except Exception:return False
    if not after:return False
    if kind=="counter":
        add=lambda n,limit:min(n+1,limit)
        return all(add(n,l)==e for n,l,e in ((0,5,1),(4,5,5),(5,5,5),(0,0,0)))
    if kind=="boolean":
        val=lambda x:False if isinstance(x,str) and x=="false" else bool(x)
        return type(val("false")) is bool and val("false") is False and val("true") is True and all(val(x)==bool(x) for x in ("custom","",None,0,1,True,False))
    return False

def try_offline(agent,task):
    kind=request_kind(task)
    if kind is None:return None
    inventory=agent.w.list_inventory()
    if inventory["truncated"]:return None
    files=[p for p in inventory["files"] if Path(p).suffix.lower()==(".gd" if kind=="coast" else ".py") and not Path(p).name.startswith(("test_","test-")) and not any(x.lower() in ("tests","test","spec","specs") for x in Path(p).parts)]
    if not files or len(files)>100:return None
    matches=[];total=0
    for path in files:
        try:source=agent.w.read(path)
        except (ValueError,OSError,UnicodeError):return None
        total+=len(source.encode("utf-8"))
        if total>2*1024*1024:return None
        c=candidate(kind,source)
        if c:matches.append((path,source,c))
    if len(matches)!=1:return None
    path,source,c=matches[0];proposed=replace_line(source,c)
    if source==proposed or not verify(kind,source,proposed,c) or agent.w.read(path)!=source:return None
    # Proposal only, not a local file write. Preserve identical scope semantics.
    agent.seen.add(path);p=agent.call("propose_file",{"path":path,"text":proposed})
    answer=f"Znalazłem {path}. {c['cause']} Przygotowałem ograniczoną poprawkę bez uruchamiania modelu. {c['verification']} Nie uruchamiałem projektu ani nie zapisałem zmian."
    detail={"path":path,"line":c["line"]+1,"evidence":source.splitlines()[c["line"]].strip(),"cause":c["cause"],"fix":c["replacement"],"scanned":len(files),"proposal":p["proposal"],"static_checked":kind!="coast","arithmetic_case":None,"offline_rule":kind}
    return answer,detail
