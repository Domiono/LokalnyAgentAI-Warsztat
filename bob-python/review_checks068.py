"""Review staged code against independently supplied local cases and dependent callers.
No unknown project code execution, no source/test change, no automatic approval.
"""
import re,hashlib
import diagnosis,python_imports052 as imports,project_import_audit065 as audit
from diagnosis_evidence065 import masked
import coding_workflow068 as workflow,helper_composition066 as composer
import example_memory059 as memory,example_repair059 as numeric_repair
from project_audit052 import read_bytes,safe_label
from function_probe059 import safe,fresh,Function
from coding_goal_host068 import EXTERNAL
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path
STALE="Projekt, dowody lub testy przeglądu zmieniły się podczas kontroli. Powtórz sprawdzenie."
BLOCK="Zatrzymałem zapis: ta poprawka powoduje potwierdzoną utratę wcześniej zaliczonych prób."
HOLD="Nie potwierdziłem pełnego zakresu przeglądu lokalnych testów. Nie uruchamiałem projektu ani nie zapisałem poprawki."
def natural_request(text):
    if not isinstance(text,str) or len(text)>300 or sensitive(text) or scrub(text)!=text:return False
    # Explicit fresh CSV comparison owns its own evidence and stale checks.
    from csv_patch_compare063 import request as csv_compare
    if csv_compare(text) is not None:return False
    t=fold(text)
    if EXTERNAL.search(t) or re.search(r"\b(?:zapisz|zatwierdz|zastosuj|odrzuc|usun|napraw|popraw)\b",t):return False
    return bool(re.search(r"\b(?:zmian\w*|poprawk\w*|propozycj\w*)\b",t) and re.search(r"\b(?:zepsuj\w*|zepsuc\w*|wplyw\w*|skutk\w*|regresj\w*|test\w*)\b",t) and re.search(r"\b(?:czy|sprawdz\w*|przetestuj\w*|jak|pokaz\w*)\b",t))
def edges(paths,sources):
    out=[]
    for p,s in sorted(sources.items()):
        if not p.endswith(".py") or diagnosis.is_test(p):continue
        for line,code in enumerate(masked(s,".py"),1):
            m=imports.IMPORT.fullmatch(code) or imports.FROM.fullmatch(code)
            if not m:continue
            state,target=audit.resolve(paths,p,m[1])
            if state=="found" and target in sources and p!=target:out.append((p,line,target))
    return out
def affected(changed,links):
    scope=set(changed)
    for _ in range(4):
        for p,i,target in links:
            if target in scope:scope.add(p)
    return scope
def expanded(path,sources,paths):
    s=sources[path]
    if path.endswith(".py"):
        try:return composer.compose(path,paths,sources)[0]
        except (ValueError,TypeError,SyntaxError,KeyError,ArithmeticError,RecursionError):pass
    return s
def bundlemap(path,s,cs,project,regular,composed,sources,paths):
    bs,unknown=workflow.bundles(path,s,cs,project,regular,sources,paths)
    # Separate existing saved composition-oracle memory (if present).
    if numeric_repair.record(composed,project,path) is not None:
        try:
            b=workflow.saved_bundle(path,s,composed,project)
            if b is not None:b.label="zapisane próby wywołań";bs.append(b)
        except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError):unknown.append("zapisane próby wywołań")
    result={}
    for b in bs:
        k=(b.kind,b.label)
        if k in result:unknown.append(b.label)
        else:result[k]=b
    return result,unknown
def example(before,after,path,old,new,b,n):
    try:
        # Existing numeric bundle exposes actual case rows (reuse integration);
        # compute real values with existing bounded numeric evaluator.
        row=b.numeric_rows[n];f=Function(old,path.endswith(".gd"));g=Function(new,path.endswith(".gd"))
        x,y=f.call(tuple(row[:-1])),g.call(tuple(row[:-1]))
        return f" Przykład {n+1}: oczekiwano {row[-1]:g}, obecnie {x:g}, po zmianie {y:g}."
    except (AttributeError,IndexError,ValueError,TypeError,ArithmeticError,RecursionError):return f" Próba {n+1} przechodzi obecnie, ale nie przejdzie po zmianie."
def report(changed,paths,sources,overlay,csvs,project,regular,composed):
    links=edges(paths,sources);scope=affected(changed,links)
    if len(scope)>8:return (HOLD,0,False)
    current=dict(sources);current.update(overlay)
    out=[];before=after=total=lost=gain=unknown=0;independent=False;untested=[]
    for p in sorted(scope):
        if p not in sources or diagnosis.is_test(p):continue
        a_text=expanded(p,sources,paths);b_text=expanded(p,current,paths)
        try:
            a,ua=bundlemap(p,a_text,csvs.get(p,{}),project,regular,composed,sources,paths)
            b,ub=bundlemap(p,b_text,csvs.get(p,{}),project,regular,composed,sources,paths)
        except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError,KeyError):a=b={};ua=["niepełne próby"];ub=[]
        if not a and not b:
            untested.append(p)
        if ua or ub:unknown+=len(set(ua+ub));independent|=any(x!="zapisane próby" for x in ua+ub)
        for key in sorted(set(a)|set(b)):
            if key[1]!="zapisane w projekcie" or p not in changed or a_text!=sources[p]:independent=True
            if key not in a or key not in b or len(a[key].baseline)!=len(b[key].baseline):unknown+=1;out.append((False,f"{safe_label(p)} / {safe_label(key[1])}: nieporównywalne próby."));continue
            aa,bb=a[key].baseline,b[key].baseline
            lp=gp=known=ab=bp=0;detail=""
            for n,(x,y) in enumerate(zip(aa,bb)):
                if "unknown" in (x,y):unknown+=1;continue
                known+=1;ab+=x=="pass";bp+=y=="pass"
                if x=="pass" and y=="fail":
                    lp+=1
                    if not detail:detail=example(aa,bb,p,a_text,b_text,a[key],n)
                if x=="fail" and y=="pass":gp+=1
            total+=known;before+=ab;after+=bp;lost+=lp;gain+=gp
            label=safe_label(key[1]);out.append((lp>0,f"{safe_label(p)} / {label}: przed {ab}/{known}, po {bp}/{known}; utracone {lp}.{detail}"))
    if not independent:return None
    head=f"Sprawdziłem wpływ poprawki na {len(scope)} powiązanych plików. Zaliczone próby: przed {before}/{total}, po {after}/{total}; utracone {lost}, naprawione {gain}, niepotwierdzone {unknown}."
    why=[f"{safe_label(p)}:{i} korzysta z {safe_label(q)}." for p,i,q in links if p in scope and q in scope][:8]
    lines=[head]+why+[v for _,v in sorted(out,key=lambda a:not a[0])[:12]]
    if untested:lines.append("Brak niezależnych prób: "+", ".join(map(safe_label,untested[:8]))+".")
    if lost:lines.append("Ta propozycja pogarsza wcześniej działające wyniki. Zapis zostanie wstrzymany; trzeba poprawić propozycję i ponownie ją sprawdzić. Nie zapisałem pliku.")
    elif unknown or untested or not total:lines.append("Część zachowania pozostaje niepotwierdzona; nie jest to dowód poprawnego działania całej aplikacji.")
    else:lines.append("Nie wykryłem utraty wcześniej zaliczonych wyników w porównanych próbach.")
    lines.append("Porównałem rzeczywiste lokalne przykłady w pamięci; zakres obejmuje jawne importy i obsługiwane próby, nie całą aplikację. Nie uruchamiałem projektu." + (" Przed zapisem powtórzę kontrolę tych samych danych." if total else ""))
    return "\n".join(lines),lost,bool(total)
def snapshot(chat,draft):
    w=chat.s.w
    if len(w.pending)!=1 or w.groups or next(iter(w.pending.values())) is not draft or not draft.get("old") or draft.get("undo"):return None
    path=draft["path"]
    if not safe(path) or not path.endswith((".py",".gd")) or diagnosis.is_test(path):return None
    if not fresh(w,draft):raise RuntimeError(STALE)
    project=chat.project_key();inv=w.list_inventory();files=sorted(p for p in inv["files"] if p.endswith((".py",".gd")))
    if inv["truncated"] or len(files)>60:return None
    sources={};marks={};size=0
    for p in files:
        if not safe(p) or not safe_path(w.root,p,{".py",".gd"}).is_file():return None
        raw=read_bytes(w,p);size+=len(raw)
        if size>2_000_000:return None
        sources[p]=raw.decode("utf8");marks[p]=workflow.sha(raw)
    if path not in sources:return None
    overlay={path:draft["text"]};paths=set(inv["files"]);scope=affected(overlay,edges(paths,sources));csvs={}
    if len(scope)>8:return None
    for p in scope:
        csvs[p]={}
        for name in workflow.companion(p,files):
            try:body=workflow.read_csv(w,name)
            except FileNotFoundError:continue
            size+=len(body)
            if size>2_000_000:return None
            csvs[p][name]=body
    regular=numeric_repair.stored(chat);composed=composer.stored(chat)
    marker={"project":project,"inventory":workflow.sha(str(inv)),"sources":marks,"csv":{p:{n:workflow.sha(c) for n,c in v.items()} for p,v in csvs.items()},"regular":workflow.sha(regular),"composed":workflow.sha(composed),"path":path,"new":workflow.sha(overlay[path])}
    return (paths,sources,overlay,csvs,project,regular,composed,marker)
def scan(chat,draft):
    snap=snapshot(chat,draft)
    if snap is None:return None
    paths,sources,overlay,csvs,project,regular,composed,marker=snap
    result=report(overlay,paths,sources,overlay,csvs,project,regular,composed)
    if snapshot(chat,draft)!=snap:raise RuntimeError(STALE)
    if result is None:return None
    return (*result,marker)
def run(chat):
    w=chat.s.w
    if len(w.pending)!=1 or w.groups:return None
    draft=next(iter(w.pending.values()))
    try:
        r=scan(chat,draft)
        if r is None:return None
        answer,lost,compared,mark=r
        if compared:draft["review_checks068"]=mark
        return answer
    except RuntimeError:return STALE
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,ArithmeticError,RecursionError):return HOLD
def verify(chat,row):
    mark=row.get("review_checks068")
    if mark is None:return
    try:r=scan(chat,row)
    except Exception as exc:raise ValueError(STALE) from exc
    if r is None or r[3]!=mark:raise ValueError(STALE)
    if r[1]:raise ValueError(BLOCK)
