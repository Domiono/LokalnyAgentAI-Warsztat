"""Propose one small, explainable arithmetic edit from explicit local examples.

The search space is finite. We neither fit arbitrary constants nor execute or
import a user's file. Every changed output remains a proposal until approval.
"""
import re
import sqlite3

import example_memory059 as memory
import function_probe059 as probe
from agent import digest
from project_audit052 import read_bytes

MORE=("Potrzebuję co najmniej trzech różnych prób. Zmień każdy argument i oczekiwany wynik "
      "przynajmniej raz. Dla dwóch argumentów podaj trzy niezależne pary.")
NONE=("Żadna z prostych zmian działania lub nawiasów nie przeszła wszystkich testów. "
      "Nie przygotowałem poprawki.")
MANY=("Kilka poprawek pasuje do tych samych wyników. Nie znalazłem rozstrzygającej próby w sprawdzonym zakresie.")
OK="Bieżący wzór przechodzi wszystkie zapisane testy. Nie przygotowałem poprawki."
BUSY="Najpierw zapisz lub odrzuć oczekującą zmianę. Nie zastąpiłem jej."
BAD=("Podaj jeden plik .py lub .gd z prostym wzorem, np. „Dopasuj wzór w koszt.py do zapisanych testów”.")
OUTDATED="Zmieniono testy, plik lub projekt. Odrzuć propozycję i dopasuj wzór ponownie."
ASK=re.compile(memory.PREFIX+r"(?:dopasuj|popraw|napraw) (?:wz[oó]r|funkcj[ęe]) (?:w )?(?:pliku )?"
               r"(.{1,185}) (?:do|wed[łl]ug|na podstawie) (?:zapisanych|zapami[ęe]tanych) "
               r"(?:test[oó]w|przyk[łl]ad[oó]w)",re.I)
LINE=re.compile(r"([ \t]+return[ \t]+)(\S(?:.*?\S)?)([ \t]*\r?)")


def request(text):
    if not isinstance(text,str) or len(text)>400 or "\n" in text:
        return None
    match=ASK.fullmatch(re.sub(r"[ \t]+"," ",text.strip()).rstrip(" .!?"))
    if not match:
        return None
    return match[1] if probe.safe(match[1]) else ""


def diverse(cases):
    if len(cases)<3 or any(len(set(col))<2 for col in zip(*cases)):
        return False
    if len(cases[0])==2:
        return True
    x,y,_=cases[0]
    a,b,_=cases[1]
    return any(abs((u-x)*(b-y)-(a-x)*(v-y))>1e-8 for u,v,_ in cases[2:])


def candidates(expr):
    """One binary operator replacement or one precedence correction."""
    tokens=list(probe.TOK.finditer(expr))
    probe.require(3<=len(tokens)<=17 and len(tokens)%2==1 and len(expr)<=220)
    for i,token in enumerate(tokens):
        word=token[0]
        if i%2==0:
            probe.require(word[0].isdigit() or re.fullmatch(probe.NAME,word))
        else:
            probe.require(word in "+-*/")
            if word=="/":
                right=tokens[i+1][0]
                probe.require(right[0].isdigit() and float(right)>0)
    for i in range(1,len(tokens),2):
        op=tokens[i]
        if op[0]!="/":
            for sign in "+-*":
                if sign!=op[0]:
                    yield expr[:op.start()]+sign+expr[op.end():]
        # Never turn an arbitrary value into a divisor.
        if op[0] in "+-" and ((i>=3 and tokens[i-2][0]=="*") or
                              (i+2<len(tokens) and tokens[i+2][0] in "*/")):
            if i>=3 and tokens[i-2][0]=="/":
                continue
            start,end=tokens[i-1].start(),tokens[i+1].end()
            yield expr[:start]+"("+expr[start:end]+")"+expr[end:]


def record(raw,project,path):
    return memory.checked(raw).get(memory.key(project,path))


SCOPE="distinguishing_case059"
HOLD="Brakuje aktualnego pytania o próbę. Dopasuj wzór ponownie."
CONFIRM=re.compile(r"zapisz wynik (-?[0-9]{1,8}(?:[.,][0-9]{1,6})?) i dopasuj wzor")
GRID=((2,3),(3,2),(4,1),(1,4),(0,1),(1,0),(0,0),(-1,2),(2,-1),(7,3),(10,4),(5,7),(3,5),(11,6),(-2,-2),(-1,-1),(1,1),(3,3),(4,4),(5,5),(0,2),(2,0))


def answer_request(text):
    if not isinstance(text,str) or len(text)>160:
        return None
    t=memory.fold(text).rstrip(" .!?")
    m=CONFIRM.fullmatch(re.sub(r"[ \t]+"," ",t))
    if m:
        return float(m[1].replace(",","."))
    return None


def distinguish(path,winners,tests):
    if not 2<=len(winners)<=8 or len(tests)>=12:
        return None
    funcs=[probe.Function(s,path.lower().endswith(".gd")) for s in winners]
    best=None
    for pair in GRID:
        args=pair[:len(tests[0])-1]
        if any(tuple(t[:-1])==args for t in tests):
            continue
        try:
            values=sorted(f.call(args) for f in funcs)
            if any(not memory.NUM.fullmatch(memory.literal(v)) for v in values):
                continue
            # Conservative connected buckets: outputs within tolerance
            # never count as separate evidence. Minimise worst remaining
            # variants; prefer the greatest number of separated pairs.
            sizes=[1]
            for x,y in zip(values,values[1:]):
                if y-x<=1e-6:sizes[-1]+=1
                else:sizes.append(1)
            if len(sizes)==len(values):return args
            if len(sizes)>1:
                score=(max(sizes),sum(n*n for n in sizes))
                if best is None or score<best[0]:best=(score,args)
        except (ValueError,ArithmeticError):
            continue
    return best[1] if best else None


def challenge(path,args):
    params=" i ".join(map(str,args))
    return (f"Kilka poprawek pasuje do tych samych wyników w {path}. "
            f"Jaki powinien być wynik dla {params}? Ta próba zawęzi lub rozróżni warianty. "
            "Napisz „Zapisz wynik [liczba] i dopasuj wzór”. Zapiszę test, a zmianę kodu pokażę do zatwierdzenia.")


def plan(raw,project,path,source,detail=None):
    probe.require(probe.safe(path))
    try:
        item=record(raw,project,path)
    except (ValueError,TypeError,ArithmeticError,RecursionError):
        return memory.CORRUPT,None
    if item is None:
        return memory.MISSING,None
    sig,rows,_=item
    f=probe.Function(source,path.lower().endswith(".gd"))
    if sig!=memory.signature(f):
        return memory.CHANGED,None
    tests=[memory.numbers(r) for r in rows]
    probe.require(all(len(t)==len(f.params)+1 for t in tests) and f.fallback is None)
    if not diverse(tests):
        return MORE,None
    cases=[(t[:-1],t[-1]) for t in tests]
    if f.chain is not None:
        import local_chain066
        candidates_with_line=local_chain066.candidates(source,f.gd,candidates)
        choices=[candidate for _,candidate in candidates_with_line]
        before,_=probe.check(path,source,cases)
        if before==len(cases):return OK,None
        winners=[]
        for i,candidate in candidates_with_line:
            try:after,_=probe.check(path,candidate,cases)
            except (ValueError,ArithmeticError):continue
            if after==len(cases):winners.append(candidate)
        i=next((line for line,candidate in candidates_with_line if candidate in winners),0)
    elif f.branch is not None:
        import branch_guard066
        choices=branch_guard066.candidates(source)
        before,_=probe.check(path,source,cases)
        if before==len(cases):return OK,None
        winners=[];uncovered=False
        for candidate in choices:
            try:
                trial=probe.Function(candidate,path.lower().endswith(".gd"))
                coverage={trial.branch_taken(args) for args,_ in cases}
                after,_=probe.check(path,candidate,cases)
                if after==len(cases) and coverage!={True,False}:uncovered=True;continue
            except (ValueError,ArithmeticError):continue
            if after==len(cases):winners.append(candidate)
        if not winners and uncovered:return "Potrzebuję zapisanych prób obejmujących obie gałęzie warunku. Nie przygotowałem poprawki.",None
        i=next((k for k,line in enumerate(source.splitlines()) if branch_guard066.COND.fullmatch(line)),0)
    else:
        lines=source.split("\n")
        found=[(i,LINE.fullmatch(s)) for i,s in enumerate(lines) if LINE.fullmatch(s)]
        probe.require(len(found)==1)
        i,match=found[0]
        expr=match[2]
        choices=list(candidates(expr))
        before,_=probe.check(path,source,cases)
        if before==len(cases):
            return OK,None
        winners=[]
        for changed in choices:
            lines[i]=match[1]+changed+match[3]
            candidate="\n".join(lines)
            try:
                after,_=probe.check(path,candidate,cases)
            except (ValueError,ArithmeticError):
                continue
            if after!=len(cases):
                continue
            winners.append(candidate)
    if not winners:
        return NONE,None
    if len(winners)>1:
        args=distinguish(path,winners,tests)
        if args is None:
            return MANY,None
        if detail is not None:
            detail.update(scope=SCOPE,path=path,source=digest(source),tests=digest(raw),_args=args)
        return challenge(path,args),None
    winner=winners[0]
    n=len(cases)
    return (f"{path}, wiersz {i+1}. Wśród {len(choices)} wariantów tylko jeden spełnia zapisane testy. "
            f"Przed zmianą {before}/{n}, po zmianie {n}/{n}. "
            "Innych danych nie zweryfikowałem. Przejrzyj różnice i zatwierdź zapis."),winner


def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(memory.KEY,)).fetchone()
    return row[0] if row else "{}"


def run(chat,path,detail=None):
    import negative_lesson065
    if not path:
        return BAD
    w=chat.s.w
    if w.pending or w.groups:
        return BUSY
    try:
        project=chat.project_key()
        raw=stored(chat)
        old=read_bytes(w,path).decode("utf-8")
        markers={}
        answer,new=plan(raw,project,path,old,markers)
        if chat.project_key()!=project or read_bytes(w,path).decode("utf-8")!=old or stored(chat)!=raw:
            return memory.STALE
        if detail is not None:
            markers.pop("_args",None)
            detail.update(markers)
        if new is not None:
            if negative_lesson065.blocked(chat,project,path,old,new):return negative_lesson065.BLOCK
            key=w.propose(path,new,expected=digest(old.replace("\r\n","\n")))["proposal"]
            w.pending[key].update(exact_old=digest(old),example_project=project)
        return answer
    except negative_lesson065.Unavailable:return negative_lesson065.UNAVAILABLE
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError,SyntaxError,sqlite3.Error):
        return BAD


def resolve(chat,prior,expected,next_detail=None):
    """Only explicit feedback to our immediately preceding question can update tests."""
    if not isinstance(prior,dict) or prior.get("kind")!="project_read" or prior.get("scope")!=SCOPE:
        return HOLD
    w=chat.s.w
    if w.pending or w.groups:
        return BUSY
    try:
        path=prior.get("path")
        project=chat.project_key()
        if project!=prior.get("project") or not isinstance(path,str) or not probe.safe(path):
            return HOLD
        raw=stored(chat)
        old=read_bytes(w,path).decode("utf-8")
        if digest(old)!=prior.get("source") or digest(raw)!=prior.get("tests"):
            return HOLD
        detail={}
        _,existing=plan(raw,project,path,old,detail)
        args=detail.get("_args")
        if existing is not None or not args or detail.get("scope")!=SCOPE:
            return HOLD
        _,value=memory.apply(raw,project,"save",path,[args+(expected,)],old)
        if (value is None or chat.project_key()!=project or old!=read_bytes(w,path).decode("utf-8")
                or w.pending or w.groups):
            return HOLD
        with chat.db:
            count=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,memory.KEY,raw)).rowcount
            if count!=1:
                return HOLD
        text="Zapisałem dodatkową próbę. "
        if chat.project_key()!=project or old!=read_bytes(w,path).decode("utf-8"):
            return text+memory.STALE
        return text+run(chat,path,next_detail)
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError,SyntaxError,sqlite3.Error):
        return HOLD


def verify(chat,row):
    if "example_project" not in row:
        return
    try:
        project=chat.project_key()
        path=row["path"]
        old=read_bytes(chat.s.w,path).decode("utf-8")
        probe.require(project==row["example_project"] and digest(old)==row["exact_old"])
        raw=stored(chat)
        if row.get("repair_transfer067"):
            import repair_transfer067
            repair_transfer067.verify(chat,row,raw,project,old)
        if row.get("repair_lesson065"):
            import repair_lesson065 as lesson
            _,_,candidate=lesson.resolve(lesson.stored(chat),raw,project,path,"replay",old)
            probe.require(candidate==row["text"])
        _,new=plan(raw,project,path,old)
        probe.require(new is not None and new==row["text"] and stored(chat)==raw)
        import negative_lesson065
        probe.require(not negative_lesson065.blocked(chat,project,path,old,new))
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError,sqlite3.Error):
        raise ValueError(OUTDATED) from None
