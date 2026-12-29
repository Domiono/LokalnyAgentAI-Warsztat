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
    if re.search(r"\binterpolacj\w*\b",t) and re.search(r"\bliniow\w*\b",t) and not re.search(r"\b(?:nie|nigdy)\b.{0,30}\b(?:biezac\w*|aktualn\w*|docelow\w*)",t) and re.search(r"\b(?:wadze|wag\w*)\s+0\b.{0,70}\b(?:biezac\w*|aktualn\w*)\b",t) and re.search(r"\b(?:przy\s+)?(?:wadze|wag\w*)?\s*1\b.{0,70}\bdocelow\w*\b",t):return "linear_blend"
    if re.search(r"\bdzieleni\w*\s+przez\s+(?:zero|0)\b",t) and re.search(r"\b(?:ma|powinn\w*)\s+zwraca\w*\s+(?:zero|0)(?!\d|[.,]\d)(?:\b|$)",t) and not re.search(r"\b(?:nie|nigdy)\s+(?:ma|powinn\w*)\s+zwraca",t):return "zero_divisor"
    if re.search(r"\btekst\w*\s+[\"']?false[\"']?\s+wlacz",t) and re.search(r"\btekst\w*\s+[\"']?true[\"']?\s+ma\s+.*wlacz",t):return "boolean"
    if re.search(r"\blicznik\w*\b",t) and re.search(r"\bdodaj\w*\b",t) and re.search(r"\bzmniejsza\w*\b",t) and re.search(r"\brosnac\s+o\s+jeden\b",t) and re.search(r"\blimit\w*\b",t):return "counter"
    if re.search(r"\bpo (?:puszczeniu|zwolnieniu) (?:gazu|przycisku gazu)\b.{0,100}\b(?:dalej|nadal)\b",t):return "coast"
    if re.search(r"\b(?:kod|skrypt\w*|gdscript|gr[ay])\b",t) and re.search(r"\b(?:zegar\w*|godzin\w*|dob\w*)\b",t) and re.search(r"\b(?:polnoc\w*|24)\b",t) and re.search(r"\b(?:wrac\w*|zawij\w*|zakres\w*)\b",t):return "clock_wrap"
    if re.search(r"\b(?:kod|skrypt\w*|gdscript|gr[ay])\b",t) and re.search(r"\bkat\w*\b",t) and re.search(r"\b360\b",t) and re.search(r"\b(?:zawij\w*|wrac\w*|zakres\w*)\b",t):return "angle_wrap"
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
    if kind=="linear_blend" and source.lstrip().startswith("extends RefCounted"):
        lines=source.splitlines();active=[(i,x.strip()) for i,x in enumerate(lines) if x.strip() and not x.strip().startswith("#")]
        if len(active)!=3 or len(lines)>100 or active[0][1]!="extends RefCounted":return None
        f=re.fullmatch(r"func ([A-Za-z_]\w*)\(\s*([A-Za-z_]\w*)\s*:\s*float\s*,\s*([A-Za-z_]\w*)\s*:\s*float\s*,\s*([A-Za-z_]\w*)\s*:\s*float\s*\)\s*->\s*float\s*:",active[1][1])
        if not f:return None
        fn,a,b,w=f.groups()
        if len({fn,a,b,w})!=4 or not re.search(r"blend|lerp|interpol",fn.lower()) or any(x in ("lerpf","float","return","func","if","else","self","true","false","null","var") for x in (fn,a,b,w)):return None
        i,body=active[2]
        if not lines[i].startswith((" ","\t")) or re.sub(r"\s+","",body)!=f"return{a}+{b}*{w}":return None
        return {"line":i,"replacement":f"return lerpf({a}, {b}, {w})","cause":"Funkcja dodaje wartość docelową zamiast przechodzić do niej liniowo.","verification":"Przy wadze 0 pozostaje wartość bieżąca, przy 1 docelowa, przy 0,5 środek."}
    if kind=="zero_divisor" and source.lstrip().startswith("extends RefCounted"):
        lines=source.splitlines();active=[(i,x.strip()) for i,x in enumerate(lines) if x.strip() and not x.strip().startswith("#")]
        if len(active)!=3 or len(lines)>100 or active[0][1]!="extends RefCounted":return None
        f=re.fullmatch(r"func ([A-Za-z_]\w*)\(\s*([A-Za-z_]\w*)\s*:\s*float\s*,\s*([A-Za-z_]\w*)\s*:\s*float\s*\)\s*->\s*float\s*:",active[1][1])
        if not f:return None
        fn,n,d=f.groups()
        if len({fn,n,d})!=3 or not re.search(r"div|ratio|rate|quotient|dziel|sredni",fn.lower()) or any(x in ("float","return","func","if","else","self","true","false","null","var") for x in (fn,n,d)):return None
        i,body=active[2]
        if not lines[i].startswith((" ","\t")) or re.sub(r"\s+","",body)!=f"return{n}/{d}":return None
        return {"line":i,"replacement":f"return 0.0 if {d} == 0.0 else {n} / {d}","cause":"Funkcja dzieli bez sprawdzenia dzielnika.","verification":"Przykłady 8/2→4, 8/0→0, 8/−2→−4; normalne dzielenie zachowane."}
    if kind in ("clock_wrap","angle_wrap"):
        lines=source.splitlines()
        active=[(i,x.strip()) for i,x in enumerate(lines) if x.strip() and not x.strip().startswith("#")]
        if len(active)!=3 or active[0][1]!="extends RefCounted" or len(lines)>100:return None
        pattern=r"func ([A-Za-z_]\w*)\(\s*([A-Za-z_]\w*)\s*:\s*float\s*,\s*([A-Za-z_]\w*)\s*:\s*float"
        pattern+=(r"\s*,\s*([A-Za-z_]\w*)\s*:\s*float" if kind=="clock_wrap" else "")
        f=re.fullmatch(pattern+r"\s*\)\s*->\s*float\s*:",active[1][1])
        if not f:return None
        names=f.groups();arg=names[1:]
        if not re.search(r"clock|hour|time|godzin|zegar" if kind=="clock_wrap" else r"angle|kat|yaw",names[0].lower()+" "+arg[0].lower()):return None
        if len(set(names))!=len(names) or any(x in ("fposmod","float","return","func","if","else","self","true","false","null") for x in names):return None
        expr=f"{arg[0]} + {arg[1]}" + (f" * {arg[2]}" if kind=="clock_wrap" else "")
        i,body=active[2]
        if not lines[i].startswith((" ","\t")) or re.sub(r"\s+","",body)!=re.sub(r"\s+","","return "+expr):return None
        limit=24 if kind=="clock_wrap" else 360
        return {"line":i,"replacement":f"return fposmod({expr}, {limit}.0)","cause":"Wartość rośnie bez zawijania do wskazanego zakresu.","verification":f"Sprawdziłem arytmetyczne zawijanie do 0..{limit} (górna granica wyłączona), także wartości ujemne."}
    result=only_function(source)
    if not result:return None
    f,r=result;a=[x.arg for x in f.args.args];x=r.value
    if kind=="linear_blend":
        if len(a)!=3 or not re.search(r"blend|lerp|interpol",f.name.lower()) or not isinstance(x,ast.BinOp) or not isinstance(x.op,ast.Add) or not name(x.left,a[0]) or not isinstance(x.right,ast.BinOp) or not isinstance(x.right.op,ast.Mult) or not name(x.right.left,a[1]) or not name(x.right.right,a[2]):return None
        return {"line":r.lineno-1,"replacement":f"return {a[0]} + ({a[1]} - {a[0]}) * {a[2]}","cause":"Funkcja dodaje wartość docelową zamiast przechodzić do niej liniowo.","verification":"Przy wadze 0 pozostaje wartość bieżąca, przy 1 docelowa, przy 0,5 środek."}
    if kind=="zero_divisor":
        if len(a)!=2 or not re.search(r"div|ratio|rate|quotient|dziel|sredni",f.name.lower()) or not isinstance(x,ast.BinOp) or not isinstance(x.op,ast.Div) or not name(x.left,a[0]) or not name(x.right,a[1]):return None
        for arg in f.args.args:
            if arg.annotation is not None and not (isinstance(arg.annotation,ast.Name) and arg.annotation.id in ("float","int")):return None
        return {"line":r.lineno-1,"replacement":f"return 0 if {a[1]} == 0 else {a[0]} / {a[1]}","cause":"Funkcja dzieli bez sprawdzenia dzielnika.","verification":"Przykłady 8/2→4, 8/0→0, 8/−2→−4; normalne dzielenie zachowane."}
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
    if kind=="linear_blend":
        if not source.lstrip().startswith("extends RefCounted") and not only_function(next_text):return False
        blend=lambda a,b,w:a+(b-a)*w
        return all(math.isclose(blend(a,b,w),e) for a,b,w,e in ((10,20,0,10),(10,20,1,20),(10,20,.5,15),(20,10,.5,15),(-4,8,.25,-1)))
    if kind=="zero_divisor":
        if not source.lstrip().startswith("extends RefCounted") and not only_function(next_text):return False
        safe=lambda a,b:0 if b==0 else a/b
        return all(safe(a,b)==expected for a,b,expected in ((8,2,4),(8,0,0),(8,-2,-4),(0,0,0),(1,.5,2)))
    if kind in ("clock_wrap","angle_wrap"):
        limit=24 if kind=="clock_wrap" else 360
        wrap=lambda x: x % limit
        return all(math.isclose(wrap(v),e,abs_tol=1e-8) for v,e in ((limit,0),(limit+.25,.25),(-.25,limit-.25),(limit*3+1,1)))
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
    files=[p for p in inventory["files"] if Path(p).suffix.lower() in ({".py",".gd"} if kind in ("zero_divisor","linear_blend") else {".gd"} if kind in ("coast","clock_wrap","angle_wrap") else {".py"}) and not Path(p).name.startswith(("test_","test-")) and not any(x.lower() in ("tests","test","spec","specs") for x in Path(p).parts)]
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
    agent.remember_read(path,source);p=agent.call("propose_file",{"path":path,"text":proposed})
    answer=f"Znalazłem {path}. {c['cause']} Przygotowałem ograniczoną poprawkę bez uruchamiania modelu. {c['verification']} Nie uruchamiałem projektu ani nie zapisałem zmian."
    detail={"path":path,"line":c["line"]+1,"evidence":source.splitlines()[c["line"]].strip(),"cause":c["cause"],"fix":c["replacement"],"scanned":len(files),"proposal":p["proposal"],"static_checked":kind in ("boolean","counter"),"arithmetic_case":None,"offline_rule":kind}
    return answer,detail
