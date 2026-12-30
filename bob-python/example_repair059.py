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
MANY=("Kilka poprawek pasuje do tych samych wyników. Dodaj próbę, która je rozróżnia.")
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


def plan(raw,project,path,source):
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
    lines=source.split("\n")
    found=[(i,LINE.fullmatch(s)) for i,s in enumerate(lines) if LINE.fullmatch(s)]
    probe.require(len(found)==1)
    i,match=found[0]
    expr=match[2]
    choices=list(candidates(expr))
    before,_=probe.check(path,source,cases)
    if before==len(cases):
        return OK,None
    winner=None
    for changed in choices:
        lines[i]=match[1]+changed+match[3]
        candidate="\n".join(lines)
        try:
            after,_=probe.check(path,candidate,cases)
        except (ValueError,ArithmeticError):
            continue
        if after!=len(cases):
            continue
        if winner is not None:
            return MANY,None
        winner=candidate
    if winner is None:
        return NONE,None
    n=len(cases)
    return (f"{path}, wiersz {i+1}. Wśród {len(choices)} wariantów tylko jeden spełnia zapisane testy. "
            f"Przed zmianą {before}/{n}, po zmianie {n}/{n}. "
            "Innych danych nie zweryfikowałem. Przejrzyj różnice i zatwierdź zapis."),winner


def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(memory.KEY,)).fetchone()
    return row[0] if row else "{}"


def run(chat,path):
    if not path:
        return BAD
    w=chat.s.w
    if w.pending or w.groups:
        return BUSY
    try:
        project=chat.project_key()
        raw=stored(chat)
        old=read_bytes(w,path).decode("utf-8")
        answer,new=plan(raw,project,path,old)
        if chat.project_key()!=project or read_bytes(w,path).decode("utf-8")!=old or stored(chat)!=raw:
            return memory.STALE
        if new is not None:
            key=w.propose(path,new,expected=digest(old.replace("\r\n","\n")))["proposal"]
            w.pending[key].update(exact_old=digest(old),example_project=project)
        return answer
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError,SyntaxError,sqlite3.Error):
        return BAD


def verify(chat,row):
    if "example_project" not in row:
        return
    try:
        project=chat.project_key()
        path=row["path"]
        old=read_bytes(chat.s.w,path).decode("utf-8")
        probe.require(project==row["example_project"] and digest(old)==row["exact_old"])
        raw=stored(chat)
        _,new=plan(raw,project,path,old)
        probe.require(new is not None and new==row["text"] and stored(chat)==raw)
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError,sqlite3.Error):
        raise ValueError(OUTDATED) from None
