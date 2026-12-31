"""Existing local configuration schema and literal reader confirm a misspelled key.
Rename only the exact existing key; preserve the user's value and other bytes.
No project code execution, no model, no defaults fabricated.
"""
import ast,re,math
from contextlib import nullcontext
import diagnosis,json_schema056 as schema
from schema_defaults_repair067 import check_source,STALE
from trace_name_repair066 import distance
from project_audit052 import read_bytes,safe_label
from program_adapters import safe_path
from function_probe059 import safe
from python_local_import064 import check
from coding_goal_host068 import authority
from coding_workflow068 import sha
import goal_contract068 as contract
HOLD="Lokalny odczyt i schemat wskazują problem ustawienia, ale nie potwierdziłem jednej bezpiecznej zamiany nazwy. Nie zmieniłem wartości."
STOP="Zatrzymałem sprawdzanie lokalnego ustawienia. Niczego nie zapisałem."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,47}"
KEY=r"[A-Za-z0-9_.-]{4,64}"
LOAD=re.compile(r"("+ID+r")\s*=\s*json\.load\(open\((['\"])([A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\.json)\2(?:\s*,\s*encoding\s*=\s*(['\"])utf-8\4)?\)\)")
HEAD=re.compile(r"def ("+ID+r")\(\):")
RETURN=re.compile(r"[ \t]+return[ \t]+("+ID+r")\[(['\"])("+KEY+r")\2\]")
def reader(source):
    try:
        tree=check(source)
        rows=[(i,x.rstrip()) for i,x in enumerate(source.splitlines(),1) if x.strip() and not x.lstrip().startswith("#")]
        if len(rows)!=4 or rows[0][1]!="import json":return None
        a=LOAD.fullmatch(rows[1][1]);h=HEAD.fullmatch(rows[2][1]);b=RETURN.fullmatch(rows[3][1])
        if not a or not h or not b or a[1]!=b[1] or a[1] in ("json","open") or h[1] in ("json","open",a[1]):return None
        if len(tree.body)!=3 or not isinstance(tree.body[0],ast.Import) or not isinstance(tree.body[1],ast.Assign) or not isinstance(tree.body[2],ast.FunctionDef):return None
        if len(tree.body[2].body)!=1 or not isinstance(tree.body[2].body[0],ast.Return):return None
        sub=tree.body[2].body[0].value
        if not isinstance(sub,ast.Subscript) or not isinstance(sub.value,ast.Name) or sub.value.id!=a[1] or not isinstance(sub.slice,ast.Constant) or sub.slice.value!=b[3]:return None
        return a[3],b[3],rows[3][0]
    except (ValueError,SyntaxError,RecursionError):return None
def prepare(source,spec,wanted):
    doc=check_source(source);rules=check_source(spec)
    if not isinstance(doc,dict) or not isinstance(rules,dict) or wanted in doc:return None
    props=rules.get("properties");required=rules.get("required")
    before=schema.report(source,spec)
    if rules.get("additionalProperties") is not False or not isinstance(props,dict) or not isinstance(required,list):return None
    missing=[k for k in required if k not in doc];extra=[k for k in doc if k not in props]
    if missing!=[wanted] or len(extra)!=1 or not re.fullmatch(KEY,extra[0]) or not before.startswith("Kontrola JSON według schematu: brak wymaganych pól 1, błędne typy 0, niedozwolone dodatkowe pola 1."):return None
    old=extra[0];value=doc[old]
    if not 1<=distance(old,wanted)<=2 or type(value) not in (str,int,float,bool,type(None)) or props.get(wanted,{}).get("type")!=schema.kind(value):return None
    if isinstance(value,str) and (len(value)>256 or any(ord(c)<32 for c in value)) or type(value) in (int,float) and (not math.isfinite(value) or abs(value)>1e12):return None
    # Flat primitive-only object permits exact JSON key token replacement.
    if any(type(v) not in (str,int,float,bool,type(None)) for v in doc.values()):return None
    matches=list(re.finditer(r'"'+re.escape(old)+r'"(?=\s*:)',source))
    if len(matches)!=1:return None
    m=matches[0];next=source[:m.start()]+'"'+wanted+'"'+source[m.end():]
    expected=dict(doc);expected[wanted]=expected.pop(old)
    if check_source(next)!=expected or not schema.report(next,spec).startswith("Kontrola JSON według schematu: brak wymaganych pól 0, błędne typy 0, niedozwolone dodatkowe pola 0."):return None
    return old,next
def semantic_authority(goal):
    # A reported broken audio subsystem is not necessarily a broken audio file.
    # Only ordinary local diagnosis/repair authority, never a second mixed action.
    import semantic_file_scope068 as sem
    from coding_goal_host068 import REPAIR,NEGATED
    from natural_chat import fold
    if sem.infer(goal)!="audio" or not diagnosis.symptom(goal):return None
    allow=authority(goal,"diagnosis")
    clean=REPAIR.sub("",NEGATED.sub(" ",fold(goal)))
    if allow is None or sem.mixed(clean):return None
    return allow
def semantic_mixed(goal):
    import semantic_file_scope068 as sem
    from artifact_intent065 import PATH
    from coding_goal_host068 import REPAIR,NEGATED
    from natural_chat import fold
    # Multiple families can otherwise evade the single-family mixed guard.
    t=fold(goal)
    return bool(not PATH.search(goal) and sem.SCOPE.search(t) and
                re.search(sem.FAMILIES["audio"][2],t) and diagnosis.symptom(goal) and
                sem.mixed(REPAIR.sub("",NEGATED.sub(" ",t))))
def semantic_inventory(chat,goal,cancelled=lambda:False):
    import semantic_file_scope068 as sem
    if sem.infer(goal)!="audio":return True
    # The code inventory intentionally excludes media; use the existing bounded
    # family metadata reader instead. Incomplete/ambiguous inventory holds.
    return sem.inventory(chat,"audio",cancelled)==[]
def scan(chat,goal,allow):
    w=chat.s.w;project=chat.project_key();inv=w.list_inventory();paths=set(inv["files"])
    if not semantic_inventory(chat,goal):return None
    if not any("/" not in p and p.endswith(".schema.json") and p[:-12]+".json" in paths for p in paths):return None
    names=sorted(p for p in paths if p.endswith(".py"))
    if inv["truncated"] or not names or len(names)>48:return None
    sources={};marks={};size=0
    for p in names:
        if not safe(p) or not safe_path(w.root,p,{".py"}).is_file():return None
        raw=read_bytes(w,p);size+=len(raw)
        if size>2_000_000:return None
        sources[p]=raw.decode("utf8");marks[p]=sha(raw)
    rank=diagnosis.rank_sources(names,sources.__getitem__,goal)
    if rank["limited"] or len([p for p in names if not diagnosis.is_test(p)])>8:return None
    hits={q["path"] for q in rank["candidates"] if q["score"]>=5}
    faults=[];configs={}
    for p in sorted(hits):
        if "/" in p or diagnosis.is_test(p):continue
        r=reader(sources[p])
        if r is None:continue
        path,key,line=r;spec=path[:-5]+".schema.json"
        if path not in paths or spec not in paths or not safe_path(w.root,path,{".json"}).is_file() or not safe_path(w.root,spec,{".json"}).is_file():continue
        for f in (path,spec):
            if f not in configs:
                raw=read_bytes(w,f);size+=len(raw)
                if size>2_000_000:return None
                configs[f]=raw.decode("utf8");marks[f]=sha(raw)
        try:
            doc=check_source(configs[path]);rule=check_source(configs[spec])
            if not isinstance(doc,dict) or not isinstance(rule,dict) or key in doc or key not in rule.get("required",[]):continue
        except (ValueError,TypeError,KeyError,RecursionError,OverflowError):continue
        try:edit=prepare(configs[path],configs[spec],key)
        except (ValueError,TypeError,KeyError,RecursionError,OverflowError):edit=None
        faults.append((p,line,path,spec,key,edit))
    if not faults:return None
    if chat.project_key()!=project or w.list_inventory()!=inv or not semantic_inventory(chat,goal) or any(sha(read_bytes(w,p))!=v for p,v in marks.items()):raise RuntimeError(STALE)
    out=[f"{safe_label(p)}:{line} odczytuje ustawienie {key} z {safe_label(path)}. Istniejący schemat {safe_label(spec)} wymaga tego pola, lecz plik go nie zawiera." for p,line,path,spec,key,edit in faults[:6]]
    if len(faults)!=1 or not faults[0][-1]:return "\n".join(out+[HOLD]),None,None,None
    p,line,path,spec,key,(old,new)=faults[0]
    if any(re.search(r"(['\"])"+re.escape(old)+r"\1",source) for source in sources.values()):
        return "\n".join(out+[HOLD+" Istnieje inne odwołanie do starej nazwy."]),None,None,None
    out.append(f"Pole {old} ma ten sam typ, a jego nazwa różni się najwyżej dwoma znakami. Kontrola według istniejącego schematu po zmianie: zero braków, błędnych typów i dodatkowych pól.")
    if not allow:return "\n".join(out+["Można zmienić samą nazwę, zachowując obecną wartość. Zgodnie z prośbą tylko sprawdziłem."]),None,None,None
    marker={"kind":"config_key068","project":project,"task":goal,"inventory":sha(str(inv)),"files":marks,"path":path,"new":sha(new)}
    return "\n".join(out+[f"Przygotowałem zmianę wyłącznie nazwy {old} → {key}; obecna wartość i reszta pliku bez zmian. Zatwierdź zapis. Nie uruchamiałem projektu."]),path,new,marker
def request(chat,goal,tool,progress=None,semantic=False):
    allow=semantic_authority(goal) if semantic else authority(goal,tool);w=chat.s.w
    def reply(message,**kwargs):
        if semantic:chat.add("user",goal)
        return chat.result(message,**kwargs)
    if allow is None or w.pending or w.groups:return None
    try:
        inventory=w.list_inventory();paths=set(inventory["files"])
        if semantic and inventory["truncated"]:return None
        if not any("/" not in p and p.endswith(".schema.json") and p[:-12]+".json" in paths for p in paths):return None
    except (ValueError,OSError,TypeError,KeyError):return None
    import research_stop059
    window=getattr(research_stop059,"local_goal_window068",lambda:nullcontext(lambda:False))
    k=None;observed=False
    try:
        with window() as stopped:
            steps=[{"id":"inspect","tool":"config_schema_evidence","args":{"candidate":allow},"effect":"local_candidate" if allow else "local_read"}]
            if allow:steps.append({"id":"review","tool":"coding_review","args":{},"effect":"review_proposal"})
            plan=contract.build(sha(goal),chat.project_key(),steps,network="none",max_steps=2)
            if stopped():return reply(STOP)
            if semantic:
                if not semantic_inventory(chat,goal,stopped):return reply(STOP) if stopped() else None
                proof=scan(chat,goal,True)
                if stopped():return reply(STOP)
                # Prove a single repair in memory, even for read-only; never stage it
                # unless the original goal independently authorizes repair.
                if proof is None or proof[2] is None:return None
                r=proof if allow else scan(chat,goal,False)
                if r is None or (not allow and scan(chat,goal,True)!=proof):raise RuntimeError(STALE)
            else:r=scan(chat,goal,allow)
            if stopped():return reply(STOP)
            if r is None:return None
            observed=True;answer,path,new,mark=r
            contract.step_result(steps[0],"verified" if new is not None else "inconclusive",{"candidate":new is not None},answer[:1800])
            if new is not None:
                old=read_bytes(w,path).decode("utf8")
                if scan(chat,goal,allow)!=r:raise RuntimeError(STALE)
                if stopped():return reply(STOP)
                k=w.propose(path,new,expected=sha(old.replace("\r\n","\n").replace("\r","\n")))["proposal"]
                if scan(chat,goal,allow)!=r:raise RuntimeError(STALE)
                if stopped():w.pending.pop(k,None);return reply(STOP)
                w.pending[k].update(exact_old=sha(old),schema_defaults067=mark)
                contract.step_result(steps[1],"awaiting_approval",{"path":path,"candidate_sha":sha(new)},"Plik bez zmian; propozycja wymaga zatwierdzenia.")
            return reply(answer,anchor={"kind":"project_read","project":chat.project_key(),"plan_sha":plan["plan_sha"]})
    except InterruptedError:
        if k:w.pending.pop(k,None)
        return reply(STOP)
    except RuntimeError:
        if k:w.pending.pop(k,None)
        return reply(STALE)
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,ArithmeticError,RecursionError):
        if k:w.pending.pop(k,None)
        return reply(HOLD) if observed else None
