"""Repair a uniquely symptom-linked, independently failing saved numeric function."""
import re,hashlib
import diagnosis
from natural_chat import fold
from diagnosis_evidence065 import tokens,masked
from project_audit052 import read_bytes,safe_label
from example_memory059 import checked,key,apply,digest
from example_repair059 import stored,plan,SCOPE,resolve as resolve_case,answer_request
from function_probe059 import safe
from project_example_repair065 import negative_guard,NegativeHold
STALE="Projekt, dowody lub zapisane próby zmieniły się podczas diagnozy. Ponów polecenie."
AMBIG="Znalazłem kilka powiązanych plików z niezaliczonymi próbami. Nie zmieniam ich w ciemno; doprecyzuj objaw."
def request(text):
    if not isinstance(text,str) or len(text)>300 or diagnosis.named_file(text):return False
    t=fold(text)
    return (diagnosis.symptom(text) or bool(re.search(r"\b(?:zaniza|zawyza|przeklamuje|nie gra|wariuje|liczy za (?:malo|duzo))\b",t))) and bool(re.search(r"\b(?:napraw|popraw|ogarnij|zaradz|usun blad|zrob z tym porzadek)\b",fold(text)))
def scan(chat,text):
    w=chat.s.w;project=chat.project_key();raw=stored(chat);data=checked(raw)
    if not data:return None
    listing=w.list_inventory();paths=sorted(p for p in listing["files"] if p.rsplit(".",1)[-1].lower() in {"py","gd"})
    if listing["truncated"] or len(paths)>60:return None
    sources={};marks={};size=0
    for p in paths:
        b=read_bytes(w,p);size+=len(b)
        if size>2_000_000:return None
        sources[p]=b.decode("utf-8");marks[p]=hashlib.sha256(b).hexdigest()
    facts=diagnosis.rank_sources(paths,sources.__getitem__,text);terms=set(facts["terms"])
    if facts["limited"]:return None
    related=[]
    ranked={r["path"]:r for r in facts["candidates"]}
    for p,source in sources.items():
        if diagnosis.is_test(p):continue
        row=ranked.get(p,{})
        if not safe(p) or key(project,p) not in data:continue
        matched=set().union(*(tokens(line)&terms for line in masked(source,"."+p.rsplit(".",1)[-1].lower())))
        if not matched and not row.get("dependencies"):continue
        a={}
        try:apply(raw,project,"patch",p,None,source,metrics=a)
        except (ValueError,TypeError,ArithmeticError,RecursionError):continue
        if a and a["passed"]<a["count"]:related.append((p,source,a))
    if not related:return None
    if project!=chat.project_key() or listing!=w.list_inventory() or raw!=stored(chat) or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
    if len(related)!=1:return AMBIG,None,None
    p,source,a=related[0]
    detail={}
    try:answer,new=plan(raw,project,p,source,detail)
    except (ValueError,TypeError,ArithmeticError,RecursionError):answer,new="Nie umiem bezpiecznie przygotować jednej poprawki.",None
    if new is None:
        if detail.get("_args"):
            marker={"project":project,"task":text,"files":marks,"inventory":digest(str(listing)),"tests":digest(raw),"path":p,"new":None,"args":list(detail["_args"]),"source":digest(source)}
            question=answer.split("Napisz „Zapisz wynik",1)[0].strip()+" Podaj samą oczekiwaną liczbę. Zapiszę tę dodatkową próbę i ponownie sprawdzę poprawkę; kod nie zostanie zapisany bez zatwierdzenia."
            return "Powiązany plik: "+safe_label(p)+". "+question,None,marker
        return "Powiązany plik: "+safe_label(p)+". "+answer+" Nie zmieniłem projektu.",None,None
    b={};apply(raw,project,"patch",p,None,new,metrics=b)
    if not b or b["count"]!=a["count"] or b["passed"]!=b["count"]:return "Nie potwierdziłem naprawy zapisanych prób.",None,None
    if "\r\n" in source and "\n" not in source.replace("\r\n",""):new=new.replace("\r\n","\n").replace("\n","\r\n")
    marker={"project":project,"task":text,"files":marks,"inventory":digest(str(listing)),"tests":digest(raw),"path":p,"new":digest(new)}
    return f"Powiązany plik: {safe_label(p)}. Zapisane niezależne próby: przed {a['passed']}/{a['count']}, po propozycji {b['passed']}/{b['count']}. Przygotowałem zmianę tylko w tym pliku. Zatwierdź zapis; nie uruchomiłem projektu ani nie zmieniłem plików.",new,marker
def handle(chat,text):
    w=chat.s.w
    if w.pending or w.groups:return None
    found=None
    try:
        found=scan(chat,text)
        if found is None:return None
        answer,new,marker=found
        if new is None:return (answer,anchor(marker)) if marker and marker.get("args") else answer
        p=marker["path"];negative_guard(chat,{p:new},marker)
        old=read_bytes(w,p)
        if hashlib.sha256(old).hexdigest()!=marker["files"][p]:raise RuntimeError(STALE)
        draft=w.propose(p,new,expected=digest(old.decode("utf-8").replace("\r\n","\n").replace("\r","\n")))
        k=draft["proposal"]
        try:
            live=scan(chat,text)
            if live!=found:raise RuntimeError(STALE)
            negative_guard(chat,{p:new},marker)
        except Exception:
            w.pending.pop(k,None);raise
        w.pending[k].update(exact_old=digest(old.decode("utf-8")),symptom_repair066=marker,example_project=marker["project"])
        return answer
    except NegativeHold as e:return str(e)
    except RuntimeError:return STALE
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,ArithmeticError,RecursionError):return "Nie przygotowałem zweryfikowanej poprawki. Projekt pozostał bez zmian." if found else None
def verify(chat,row):
    marker=row.get("symptom_repair066")
    if marker is None:return
    try:found=scan(chat,marker["task"])
    except Exception as e:raise ValueError(STALE) from e
    if found is None or found[2]!=marker or found[1]!=row.get("text") or marker["path"]!=row["path"]:raise ValueError(STALE)
    negative_guard(chat,{row["path"]:row["text"]},marker)


def anchor(marker):
    return {"kind":"project_read","scope":SCOPE,"path":marker["path"],"project":marker["project"],"source":marker["source"],"tests":marker["tests"],"symptom066":marker}

def reply_value(text,prior):
    if not isinstance(prior,dict) or not prior.get("symptom066"):return None
    explicit=answer_request(text)
    if explicit is not None:return explicit
    t=fold(text).strip().rstrip(" .!?")
    m=re.fullmatch(r"(?:powinno byc |wynik to |wynik |ma byc )?(-?[0-9]{1,6}(?:[.,][0-9]{1,6})?)",t)
    return float(m[1].replace(",",".")) if m else None

def feedback(chat,prior,expected):
    marker=prior.get("symptom066")
    w=chat.s.w
    if w.pending or w.groups:return "Najpierw zakończ poprzednią propozycję.",None
    try:
        if not isinstance(marker,dict) or prior!=anchor(marker):return STALE,None
        current=scan(chat,marker["task"])
        if current is None or current[2]!=marker or current[1] is not None:return STALE,None
        answer=resolve_case(chat,{k:v for k,v in prior.items() if k!="symptom066"},expected)
        if not answer.startswith("Zapisałem dodatkową próbę"):return answer,None
        fresh=scan(chat,marker["task"])
        if w.pending:
            if len(w.pending)!=1 or fresh is None or fresh[1] is None or fresh[2] is None:
                w.pending.clear();return "Zapisałem dodatkową próbę. "+STALE,None
            row=next(iter(w.pending.values()))
            if row["path"]!=fresh[2]["path"] or row["text"]!=fresh[1]:
                w.pending.clear();return "Zapisałem dodatkową próbę. "+STALE,None
            row["symptom_repair066"]=fresh[2]
            return answer,None
        if fresh and fresh[2] and fresh[2].get("args"):
            return "Zapisałem dodatkową próbę. "+fresh[0],anchor(fresh[2])
        return answer,None
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,ArithmeticError,RuntimeError,RecursionError):
        if isinstance(marker,dict):
            for pid,row in list(w.pending.items()):
                if row.get("path")==marker.get("path") and row.get("example_project")==marker.get("project"):w.pending.pop(pid,None)
        return STALE,None
