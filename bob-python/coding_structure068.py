"""Cross-source local diagnosis using the existing ranker/import resolver/repair.
A graph is observational, not proof of runtime execution. No project imports.
"""
import hashlib,re
from function_probe059 import safe as safe_source
import diagnosis,python_imports052 as imports,project_import_audit065 as audit
import package_import_repair066 as repair,goal_contract068 as contract
import negative_lesson065 as negative
from diagnosis_evidence065 import masked
from project_audit052 import read_bytes,safe_label
from program_adapters import safe_path
from coding_goal_host068 import authority
from contextlib import nullcontext
from coding_workflow068 import sha
HOLD="Nie potwierdziłem pełnej lokalnej struktury projektu. Niczego nie zmieniłem."
STOP="Zatrzymałem analizę powiązanych plików. Niczego nie zapisałem."
def inspect(goal,paths,sources,project,allow):
    # Existing ranker scores executable identifiers, not textual instructions.
    rank=diagnosis.rank_sources(list(sources),sources.__getitem__,goal)
    roots=[r["path"] for r in rank["candidates"] if r["score"]>=5]
    if not roots or rank["limited"] or len([p for p in sources if not diagnosis.is_test(p)])>8:return None
    edges=[];missing=[];uncertain=False
    for p,s in sorted(sources.items()):
        if diagnosis.is_test(p):continue
        for i,line in enumerate(masked(s,".py"),1):
            if re.search(r"\b(?:sys\.path|__path__|__getattr__|extend_path|__import__)\b",line):uncertain=True
            m=imports.IMPORT.fullmatch(line) or imports.FROM.fullmatch(line)
            if not m:
                if line.strip().startswith(("from ","import ")) or "import_module(" in line:uncertain=True
                continue
            state,target=audit.resolve(paths,p,m[1])
            if state=="found" and target in sources and not diagnosis.is_test(target):edges.append((p,i,target))
            elif state=="missing":missing.append((p,i,target))
            elif state=="ambiguous":uncertain=True
    # A missing import in a ranked file alone is not a multi-file proof.
    reach=set(roots);links=[]
    for _ in range(4):
        for edge in edges:
            if edge[0] in reach:
                if edge not in links:links.append(edge)
                reach.add(edge[2])
    if not links:return None
    # A concrete lexical error in the related source has priority over
    # an import-only graph (legacy diagnosis/fallback can explain the actual error).
    import python_lexical063
    if any(python_lexical063.scan(sources[p])[0]=="error" for p in reach):return None
    relevant=[x for x in missing if x[0] in reach]
    out=["Plan lokalny: powiązałem wskazówki z opisu z "+str(len(reach))+" plikami Python i sprawdziłem jawne importy."]
    for p,i,q in links[:8]:out.append(f"{safe_label(p)}:{i} → {safe_label(q)}")
    for p,i,q in relevant[:8]:out.append(f"{safe_label(p)}:{i} — brak {safe_label(q)}.py lub __init__.py widocznego pakietu.")
    if not relevant:
        import coding_symbol068
        symbol=coding_symbol068.inspect(paths,sources,links,reach,allow,uncertain or bool(missing))
        if symbol is not None:return "\n".join(out+[symbol[0]]),symbol[1],symbol[2],"symbol"
        out.append("Nie wykryłem brakującego modułu w tych jawnych powiązaniach. To nie wyklucza błędu wykonania. Nie uruchamiałem projektu.")
        return "\n".join(out),None,None
    # Require actual caller→fault edge; do not stage from a name match alone.
    if not allow or uncertain or len(missing)!=1 or len(relevant)!=1 or not any(e[2]==relevant[0][0] and e[0]!=e[2] for e in links):
        out.append("Nie ma jednej bezpiecznej zmiany w potwierdzonym zakresie. Nie uruchamiałem projektu i nie zmieniłem plików.")
        return "\n".join(out),None,None
    selected=repair.select(paths,sources)
    if not selected or not selected[2] or selected[1]!=relevant[0][0]:
        out.append(repair.HOLD);return "\n".join(out),None,None
    # Existing verified repair adapter provides candidate and exact CAS marker.
    out.append(selected[0]);return "\n".join(out),selected[1],selected[2]
def scan(chat,goal,allow):
    w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=set(inv["files"])
    names=sorted(p for p in paths if p.endswith(".py"))
    if inv["truncated"] or len(names)<3 or len(names)>48:return None
    sources={};marks={};size=0
    for p in names:
        if not safe_source(p) or not safe_path(w.root,p,{".py"}).is_file():return None
        b=read_bytes(w,p);size+=len(b)
        if size>2_000_000:return None
        sources[p]=b.decode("utf8");marks[p]=sha(b)
    result=inspect(goal,paths,sources,project,allow)
    if result is None:return None
    if chat.project_key()!=project or w.list_inventory()!=inv or any(sha(read_bytes(w,p))!=v for p,v in marks.items()):raise RuntimeError(repair.STALE)
    marker=None
    if result[2]:
        if len(result)==4 and result[3]=="symbol":
            marker={"kind":"symbol068","goal":goal,"project":project,"inventory":sha(str(inv)),"files":marks,"path":result[1],"new":sha(result[2])}
        else:
            legacy=repair.scan(chat)
            if not legacy or legacy[1]!=result[1] or legacy[2]!=result[2] or legacy[3]["files"]!=marks:raise RuntimeError(repair.STALE)
            marker=legacy[3]
    return (*result[:3],marker,sha(str(inv)),marks)
def plan(chat,goal,allow):
    steps=[{"id":"inspect","tool":"coding_dependency_graph","args":{"candidate":allow},"effect":"local_candidate" if allow else "local_read"}]
    if allow:steps.append({"id":"review","tool":"coding_review","args":{},"effect":"review_proposal"})
    return contract.build(sha(goal),chat.project_key(),steps,network="none",max_steps=2)
def request(chat,goal,tool,progress=None):
    allow=authority(goal,tool)
    w=chat.s.w
    if allow is None or w.pending or w.groups:return None
    # No exact filename/technical command is required. Existing precise routes precede this.
    import research_stop059
    window=getattr(research_stop059,"local_goal_window068",lambda:nullcontext(lambda:False))
    k=None;found=False
    try:
        with window() as stopped:
            p=plan(chat,goal,allow)
            if progress:progress("Sprawdzam lokalne powiązania źródeł…")
            if stopped():return chat.result(STOP)
            r=scan(chat,goal,allow)
            if stopped():return chat.result(STOP)
            if r is None:return None
            found=True
            answer,path,new,mark,inventory,marks=r
            fact=contract.step_result(p["steps"][0],"verified",{"source_count":len(marks),"inventory_sha":inventory,"candidate":new is not None},answer[:1800])
            if new is not None:
                # Evidence is exact and rechecked again before approval.
                if not allow or not mark:raise ValueError(HOLD)
                old=read_bytes(w,path).decode("utf8")
                if negative.blocked(chat,mark["project"],path,old,new):return chat.result(negative.BLOCK)
                if scan(chat,goal,allow)!=r:raise RuntimeError(repair.STALE)
                if stopped():return chat.result(STOP)
                k=w.propose(path,new,expected=sha(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
                if scan(chat,goal,allow)!=r:raise RuntimeError(repair.STALE)
                if stopped():w.pending.pop(k,None);return chat.result(STOP)
                w.pending[k].update(exact_old=sha(old),package_import066=mark,coding_structure068=True)
                contract.step_result(p["steps"][1],"awaiting_approval",{"path":path,"candidate_sha":sha(new)},"Plik bez zmian; propozycja wymaga zatwierdzenia.")
            return chat.result(answer,anchor={"kind":"project_read","project":chat.project_key(),"plan_sha":p["plan_sha"],"coding_structure068":True})
    except negative.Unavailable:
        if k:w.pending.pop(k,None)
        return chat.result(negative.UNAVAILABLE)
    except RuntimeError:
        if k:w.pending.pop(k,None)
        return chat.result(repair.STALE)
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):
        if k:w.pending.pop(k,None)
        return chat.result(HOLD) if found else None
