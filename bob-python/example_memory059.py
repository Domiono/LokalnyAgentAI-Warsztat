"""Project-bound numerical regression examples. Store only explicitly requested cases.

The file/function identifiers are hashed. A proposed correction cannot promote a
test to "previously passing". Re-read the current file before committing any update.
"""
from decimal import Decimal
import hashlib
import json
import math
import re
import sqlite3

import function_probe059 as probe
from natural_chat import fold
from project_audit052 import read_bytes

KEY="saved_math_cases059"
HELP=("Podaj plik i oczekiwane wyniki, np. „Zapamiętaj testy funkcji w math.py dla 8 i 2 wynik 5”. "
      "Możesz też napisać „Powtórz testy w math.py” albo „Powtórz testy poprawki”.")
MISSING="Nie mam zapisanych testów dla tego pliku w wybranym projekcie."
CHANGED="Zmieniła się nazwa funkcji, argumenty lub typy. Pomiń stare testy albo usuń je i zapisz nowe."
CORRUPT="Nie mogę zweryfikować zapisanych testów. Nie zastąpiłem pamięci."
CONFLICT="Te same argumenty mają już inny oczekiwany wynik. Nie zastąpiłem zapisanych testów."
CAPACITY="Można zachować po 12 przykładów dla 24 plików. Usuń niepotrzebne testy, aby dopisać nowe."
DELETED="Usunąłem zapisane testy tego pliku. Kod pozostał bez zmian."
STALE="Plik zmienił się w czasie kontroli. Ponów testy."
MISMATCH="Nie zgadza się plik, zestaw argumentów lub poprzedni wynik. Nie zmieniłem testów."
UNCHANGED="Dla tych argumentów wynik pozostaje taki sam. Nie zmieniłem testów."
REPLACE_HELP="Podaj jeden zapisany przykład, np. „Popraw wynik testu w math.py dla 8 i 2 z 9 na 5”."
PREFIX=r"(?:(?:bob,?|pros[zż][ęe]) )?"
SHA=re.compile("[a-f0-9]{64}")
NUM=re.compile(r"-?(?:0|[1-9][0-9]{0,7})(?:\.[0-9]{1,6})?")


def request(text):
    if not isinstance(text,str) or len(text)>8000:
        return None
    t=re.sub(r"[ \t]+"," ",text.strip()).rstrip(" .!?")
    if re.match(PREFIX+r"(?:popraw|zmie[nń]) wynik testu\b",t,re.I):
        n = probe.NUMBER
        change = re.fullmatch(PREFIX+r"(?:popraw|zmie[nń]) wynik testu w (?:pliku )?("+probe.PATH+
                              ") dla "+n+"(?: i "+n+")? z "+n+" na "+n,t,re.I)
        if not change or not probe.safe(change[1]):
            return ("change_help",None,None)
        values=tuple(float(item.replace(",",".")) for item in change.groups()[1:] if item is not None)
        return ("change",change[1],[values[:-1],values[:-2]+values[-1:]])
    m=re.fullmatch(PREFIX+r"(zapami[ęe]taj|zapisz|poka[zż]|powt[oó]rz|usu[nń]) (?:zapisane |zapami[ęe]tane )?"
                   r"testy(?: (?:funkcji|liczbowe))? (.*)",t,re.I|re.S)
    if not m:
        return None
    cmd=fold(m[1])
    tail=m[2]
    if cmd=="powtorz" and fold(tail)=="poprawki":
        return ("patch",None,None)
    match=re.fullmatch(r"(?:(?:dla|w|z) )?(?:pliku )?("+probe.PATH+r")(?: dla (.+))?",tail,re.I)
    invalid=("help",None,None)
    if not match:
        # Keep unrelated commands (e.g. all project tests) available to the regular router.
        return invalid if cmd in ("zapamietaj","zapisz","usun") or ".py" in tail or ".gd" in tail else None
    path=match[1]
    if not probe.safe(path):
        return invalid
    if cmd in ("zapamietaj","zapisz"):
        parsed=probe.request("Przetestuj funkcję w "+path+" dla "+(match[2] or ""))
        if not parsed or parsed[0]!="file":
            return invalid
        return ("save",path,[tuple(args)+(expected,) for args,expected in parsed[2]])
    if match[2]:
        return invalid
    return ({"pokaz":"show","powtorz":"run","usun":"drop"}[cmd],path,None)


def digest(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def key(project,path):
    probe.require(SHA.fullmatch(project) and probe.safe(path))
    return digest(project+"\n"+path)


def signature(f):
    return digest(("gd" if f.gd else "py")+"|"+f.name+"|"+(f.ret or "")+"|"+
                  "|".join(name+":"+(kind or "") for name,kind in f.params))


def literal(n):
    if n==0:
        return "0"
    return format(Decimal(str(n)).normalize(),"f")


def numbers(row):
    probe.require(type(row) is list and 2<=len(row)<=3 and
                  all(type(s) is str and NUM.fullmatch(s) and literal(float(s))==s for s in row))
    return tuple(map(float,row))


def checked(raw):
    def plain(entries):
        result=dict(entries)
        probe.require(len(result)==len(entries))
        return result
    probe.require(type(raw) is str and len(raw)<=32768)
    data=json.loads(raw,object_pairs_hook=plain)
    probe.require(type(data) is dict and len(data)<=24)
    for k,item in data.items():
        probe.require(SHA.fullmatch(k) and type(item) is list and len(item)==3)
        sig,rows,ever=item
        probe.require(type(sig) is str and SHA.fullmatch(sig) and type(rows) is list and 1<=len(rows)<=12)
        probe.require(type(ever) is int and 0<=ever<(1<<len(rows)))
        args=[numbers(row)[:-1] for row in rows]
        probe.require(len(set(args))==len(args) and len({len(v) for v in args})==1)
    return data


def apply(raw,project,mode,path,examples,source,*,metrics=None):
    try:
        data=checked(raw)
    except (ValueError,TypeError,RecursionError,OverflowError):
        return CORRUPT,None
    k=key(project,path)
    if k not in data and mode!="save":
        return MISSING,None
    if mode=="drop":
        del data[k]
        return DELETED,json.dumps(data,separators=(",",":"))
    if mode=="show":
        _,rows,ever=data[k]
        return "\n".join([f"Testy {path}. Oczekiwane wyniki, bez uruchamiania."]+
                         [" i ".join(row[:-1])+" → "+row[-1]+(" (wcześniej zaliczony)" if ever&(1<<i) else " (niepotwierdzony)")
                          for i,row in enumerate(rows)]),None
    probe.require(mode in ("save","run","patch","change"))
    f=probe.Function(source,path.lower().endswith(".gd"))
    sig=signature(f)
    if k not in data:
        if len(data)>=24:
            return CAPACITY,None
        data[k]=[sig,[],0]
    prior,rows,ever=data[k]
    if sig!=prior:
        return CHANGED,None
    if mode=="save":
        probe.require(examples and 1<=len(examples)<=12)
        for example in examples:
            row=[literal(n) for n in example]
            numbers(row)
            match=next((r for r in rows if r[:-1]==row[:-1]),None)
            if match:
                if match!=row:
                    return CONFLICT,None
                continue
            if len(rows)>=12:
                return CAPACITY,None
            rows.append(row)
    if mode=="change":
        probe.require(examples and len(examples)==2)
        old,new=([literal(n) for n in sample] for sample in examples)
        probe.require(numbers(old)[:-1]==numbers(new)[:-1])
        if old not in rows:
            return MISMATCH,None
        if new==old:
            return UNCHANGED,None
        index=rows.index(old)
        rows[index]=new
        # A previous success only applies to the old expectation.
        ever &= ~(1<<index)
    success=0
    failures=[]
    for i,row in enumerate(rows):
        values=numbers(row)
        try:
            got=f.call(values[:-1])
            if math.isclose(got,values[-1],rel_tol=0,abs_tol=1e-8):
                success|=1<<i
                continue
            result=probe.fmt(got)
        except probe.ZeroDivisor:
            probe.require(f.branch is not None or f.chain is not None or len(f.params)==2 and f.expr.tokens==[f.params[0][0],"/",f.params[1][0]])
            result="dzielenie przez zero"
        failures.append(f"Próba {i+1}. Wynik {result}, oczekiwano {probe.fmt(values[-1])}.")
    label={"save":"Zapamiętałem testy dla","run":"Plik","patch":"Propozycja","change":"Poprawiłem wynik jednego testu w"}[mode]
    lost=bin(ever&~success).count("1")
    answer=[f"{label} {path}. Zaliczone {len(rows)-len(failures)}/{len(rows)}."]
    if metrics is not None:
        metrics.update(passed=len(rows)-len(failures),count=len(rows),lost=lost,mask=success)
    if lost:
        answer.append(f"Wcześniej działały, teraz zawodzą: {lost}.")
    answer.extend(failures[:3])
    if mode=="patch":
        answer.append("Sprawdziłem propozycję bez zapisu. Nie zmieniam historii wyników.")
        return "\n".join(answer),None
    data[k][2]=ever|success
    answer.append("Sprawdziłem wzór lokalnie bez uruchamiania projektu.")
    value=json.dumps(data,separators=(",",":"))
    checked(value)
    return "\n".join(answer),value if value!=raw else None


def compare(raw,project,path,source,proposal):
    """Compare the same numbered tests without changing the saved success history."""
    after={}
    answer,_=apply(raw,project,"patch",path,None,proposal,metrics=after)
    if not after:
        return answer
    before={}
    try:
        apply(raw,project,"patch",path,None,source,metrics=before)
    except (TypeError,ValueError,ArithmeticError,RecursionError):
        before.clear()
    if not before or before["count"]!=after["count"]:
        return answer+"\nNie mogę porównać wyników z obecną wersją pliku."
    gains=after["mask"]&~before["mask"]
    losses=before["mask"]&~after["mask"]
    count=after["count"]
    report=(f"Plik {before['passed']}/{count}, poprawka {after['passed']}/{count}. "
            f"Naprawione próby: {bin(gains).count('1')}. Utracone: {bin(losses).count('1')}.")
    if losses:
        indices=", ".join(str(i+1) for i in range(count) if (1<<i)&losses)
        report+="\nUwaga! Poprawka psuje próby nr "+indices+". Przejrzyj ją przed zapisem."
    return answer.split("\n",1)[0]+"\n"+report+"\n"+answer.partition("\n")[2]


def handle(chat,req,detail=None):
    mode,path,examples=req
    if mode=="change_help":
        return REPLACE_HELP
    if mode=="help":
        return HELP
    draft=None
    w=chat.s.w
    try:
        if mode=="patch":
            if len(w.pending)!=1 or w.groups:
                return probe.NO_PATCH
            draft=next(iter(w.pending.values()))
            path=draft["path"]
            if not probe.safe(path) or not probe.fresh(w,draft):
                return probe.STALE
        project=chat.project_key()
        row=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(KEY,)).fetchone()
        raw=row[0] if row else "{}"
        source=read_bytes(w,path).decode("utf-8") if mode not in ("show","drop") else None
        if draft:
            answer,value=compare(raw,project,path,source,draft["text"]),None
        else:
            answer,value=apply(raw,project,mode,path,examples,source)
        if chat.project_key()!=project or (source is not None and read_bytes(w,path).decode("utf-8")!=source):
            return STALE
        if draft and (not probe.fresh(w,draft) or len(w.pending)!=1 or w.groups or
                      next(iter(w.pending.values())) is not draft):
            return probe.STALE
        if draft:
            live=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(KEY,)).fetchone()
            if (live[0] if live else "{}")!=raw:
                return STALE
        if value is not None:
            with chat.db:
                if row:
                    count=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,KEY,raw)).rowcount
                else:
                    count=chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,value)).rowcount
                if count!=1:
                    return STALE
        if detail is not None and mode in ("run","save") and not w.pending and not w.groups:
            try:
                import example_feedback069 as feedback
                live=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
                expected=value if value is not None else raw
                if live and live[0]==expected and chat.project_key()==project and read_bytes(w,path).decode("utf-8")==source:
                    item=feedback.marker(expected,project,path,source,answer)
                    if item:detail[feedback.KEY]=item
            except (ValueError,OSError,TypeError,KeyError,ArithmeticError,UnicodeError,RecursionError,sqlite3.Error):pass
        return answer
    except sqlite3.Error:
        return "Nie potwierdziłem zapisu testów. Sprawdź wolne miejsce."
    except (TypeError,ValueError,KeyError,ArithmeticError,UnicodeError,OSError,RecursionError):
        return probe.UNSUPPORTED
