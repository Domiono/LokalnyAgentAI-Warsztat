"""Transfer one verified arithmetic operator edit to a parameter-renamed function.
No imported or executed project code. Both independent saved example suites required.
"""
import re,sqlite3,math
from agent import digest
from natural_chat import fold
from project_audit052 import read_bytes
import repair_lesson065 as lesson,example_repair059 as repair,example_memory059 as mem,function_probe059 as probe,negative_lesson065 as negative

BAD="Nie przeniosłem sprawdzonej naprawy. Wymagam potwierdzonej źródłowej zmiany jednego operatora, tego samego wzoru w drugim pliku (dopuszczam inne nazwy argumentów) i niezależnych zapisanych testów, które potwierdzają tylko tę zmianę."
STALE="Źródło doświadczenia, wzór albo testy zmieniły się. Nie proponuję przeniesienia."
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)przenie[śs] sprawdzon[ąa] napraw[ęe] wzoru z (?:pliku )?(.+?) do (?:pliku )?(.+)",t)
    if m:return m[1],m[2]
    if fold(t).startswith("przenies sprawdzona naprawe wzoru"):return "", ""
    return None

def simple(path,source):
    lesson.clean(source);f=probe.Function(source,path.lower().endswith(".gd"))
    if f.branch is not None or f.chain is not None or f.fallback is not None:raise ValueError(BAD)
    lines=source.split("\n");found=[(i,repair.LINE.fullmatch(s)) for i,s in enumerate(lines) if repair.LINE.fullmatch(s)]
    if len(found)!=1:raise ValueError(BAD)
    i,line=found[0];text=line[2];tokens=list(probe.TOK.finditer(text))
    if [m[0] for m in tokens]!=f.expr.tokens or not 3<=len(tokens)<=17 or len(tokens)%2!=1:raise ValueError(BAD)
    norm=[];params={p:n for n,(p,_) in enumerate(f.params)}
    for j,t in enumerate(tokens):
        word=t[0]
        if j%2:
            if word not in "+-*/":raise ValueError(BAD)
            norm.append(word)
        else:
            if word in params:norm.append("$"+str(params[word]))
            elif word[0].isdigit():norm.append(word)
            else:raise ValueError(BAD)
    return f,lines,i,line,tokens,(f.gd,tuple(x[1] for x in f.params),f.ret,tuple(norm))

def change(parts,index,sign):
    _,lines,i,line,tokens,_=parts;t=tokens[index];body=line[2]
    copy=list(lines);copy[i]=line[1]+body[:t.start()]+sign+body[t.end():]+line[3]
    return "\n".join(copy)

def branch_shape(path,source):
    """Match the entire safe condition and both return expressions modulo parameter names."""
    lesson.clean(source);f=probe.Function(source,path.lower().endswith(".gd"))
    if f.branch is None:raise ValueError(BAD)
    params={name:"$"+str(i) for i,(name,_) in enumerate(f.params)}
    lhs,op,rhs,yes,no=f.branch
    def normalized(expr):return tuple(params.get(t,t) for t in expr.tokens)
    return f,(f.gd,tuple(kind for _,kind in f.params),f.ret,normalized(lhs),op,normalized(rhs),normalized(yes),normalized(no))

def branch_plan(record,tests,project,src,dst,source,destination,count):
    import branch_guard066 as branch
    fixed,fixed_shape=branch_shape(src,source)
    old=[v for v in branch.candidates(source) if digest(v)==record[0]]
    if len(old)!=1:raise ValueError(BAD)
    before=old[0]
    _,repaired=repair.plan(tests,project,src,before)
    if repaired!=source:raise ValueError(STALE)
    prior,prior_shape=branch_shape(src,before)
    target,target_shape=branch_shape(dst,destination)
    if prior_shape!=target_shape:raise ValueError(BAD)
    new_op=fixed.branch[1];old_op=prior.branch[1]
    matches=[v for v in branch.candidates(destination) if branch_shape(dst,v)[0].branch[1]==new_op]
    if len(matches)!=1:raise ValueError(BAD)
    candidate=matches[0]
    old_examples=repair.record(tests,project,src);new_examples=repair.record(tests,project,dst)
    if old_examples is None or new_examples is None:raise ValueError(BAD)
    old_inputs={tuple(mem.numbers(r)[:-1]) for r in old_examples[1]}
    rows=[mem.numbers(r) for r in new_examples[1]]
    cases=[(r[:-1],r[-1]) for r in rows]
    if not repair.diverse(rows):raise ValueError(BAD)
    independent=False
    for args,expected in cases:
        if tuple(args) in old_inputs:continue
        try:independent|=not math.isclose(target.call(args),expected,rel_tol=0,abs_tol=1e-8)
        except probe.ZeroDivisor:independent=True
    if not independent:raise ValueError(BAD)
    _,verified=repair.plan(tests,project,dst,destination)
    if candidate!=verified:raise ValueError(BAD)
    # Both branch paths are actually exercised after repair.
    corrected,_=branch_shape(dst,candidate)
    if {corrected.branch_taken(args) for args,_ in cases}!={True,False}:raise ValueError(BAD)
    passed,_=probe.check(dst,destination,cases);total=len(cases)
    return f"Przeniosłem sprawdzoną zmianę warunku {old_op} → {new_op} z {src} do podobnej funkcji w {dst}. Źródło: {count}/{count} zaliczonych prób. Drugi plik: przed {passed}/{total}, po {total}/{total}; obie gałęzie i co najmniej jedna nowa niezależna próba. Przejrzyj propozycję i zatwierdź zapis. Nie uruchomiłem kodu.",candidate

def plan(raw,tests,project,src,dst,source,destination):
    if not probe.safe(src) or not probe.safe(dst) or src==dst or src.lower().rsplit(".",1)[-1]!=dst.lower().rsplit(".",1)[-1]:raise ValueError(BAD)
    record=lesson.load(raw).get(mem.key(project,src))
    if not record:raise ValueError(BAD)
    test_hash,count=lesson.proof(tests,project,src)
    if record[1]!=digest(source) or record[2:]!=[test_hash,count]:raise ValueError(STALE)
    actual=probe.Function(source,src.lower().endswith(".gd"))
    if actual.branch is not None:return branch_plan(record,tests,project,src,dst,source,destination,count)
    fixed=simple(src,source)
    # Reverse exactly one +-*-operator; matching original digest proves exact bytes.
    possible=[]
    for i,t in enumerate(fixed[4]):
        if i%2==0 or t[0] not in "+-*":continue
        for sign in "+-*":
            if sign==t[0]:continue
            before=change(fixed,i,sign)
            if digest(before)==record[0]:possible.append((i,sign,t[0],before))
    if len(possible)!=1:raise ValueError(BAD)
    index,old_op,new_op,before=possible[0]
    _,repaired=repair.plan(tests,project,src,before)
    if repaired!=source:raise ValueError(STALE)
    prior=simple(src,before);target=simple(dst,destination)
    if prior[5]!=target[5]:raise ValueError(BAD)
    candidate=change(target,index,new_op)
    # Destination itself must have an independently discriminating saved suite.
    old_examples=repair.record(tests,project,src);new_examples=repair.record(tests,project,dst)
    if old_examples is None or new_examples is None:raise ValueError(BAD)
    old_inputs={tuple(mem.numbers(r)[:-1]) for r in old_examples[1]}
    rows=[mem.numbers(r) for r in new_examples[1]]
    cases=[(r[:-1],r[-1]) for r in rows]
    if not repair.diverse(rows):raise ValueError(BAD)
    # Require at least one failing fresh input not already in the source test suite.
    old_f=target[0]
    if not any(tuple(args) not in old_inputs and not math.isclose(old_f.call(args),expected,rel_tol=0,abs_tol=1e-8) for args,expected in cases):raise ValueError(BAD)
    _,verified=repair.plan(tests,project,dst,destination)
    if candidate!=verified:raise ValueError(BAD)
    passed,_=probe.check(dst,destination,cases);total=len(cases)
    return f"Przeniosłem sprawdzoną zmianę operatora {old_op} → {new_op} z {src} do podobnego wzoru w {dst}. Źródło: {count}/{count} zaliczonych prób. Drugi plik: przed {passed}/{total}, po {total}/{total}; co najmniej jedna nowa niezależna próba odróżnia wariant. Przejrzyj propozycję i zatwierdź zapis. Nie uruchomiłem kodu.",candidate

def handle(chat,command):
    src,dst=command;w=chat.s.w
    if w.pending or w.groups:return repair.BUSY
    try:
        if not probe.safe(src) or not probe.safe(dst):return BAD
        project=chat.project_key();raw=lesson.stored(chat);tests=repair.stored(chat)
        old_source=read_bytes(w,src).decode("utf-8");old_dest=read_bytes(w,dst).decode("utf-8")
        answer,candidate=plan(raw,tests,project,src,dst,old_source,old_dest)
        if (project!=chat.project_key() or raw!=lesson.stored(chat) or tests!=repair.stored(chat)
            or old_source!=read_bytes(w,src).decode("utf-8") or old_dest!=read_bytes(w,dst).decode("utf-8")):return STALE
        if negative.blocked(chat,project,dst,old_dest,candidate):return negative.BLOCK
        key=w.propose(dst,candidate,expected=digest(old_dest.replace("\r\n","\n")))["proposal"]
        w.pending[key].update(exact_old=digest(old_dest),example_project=project,repair_transfer067=src)
        return answer
    except negative.Unavailable:return negative.UNAVAILABLE
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,ArithmeticError,sqlite3.Error,RecursionError):return BAD

def verify(chat,row,raw,project,old):
    src=row.get("repair_transfer067");dst=row["path"]
    if not probe.safe(src):raise ValueError(STALE)
    proof=lesson.stored(chat);source=read_bytes(chat.s.w,src).decode("utf-8")
    _,candidate=plan(proof,raw,project,src,dst,source,old)
    if (candidate!=row["text"] or source!=read_bytes(chat.s.w,src).decode("utf-8") or proof!=lesson.stored(chat)
        or raw!=repair.stored(chat) or project!=chat.project_key()):raise ValueError(STALE)
