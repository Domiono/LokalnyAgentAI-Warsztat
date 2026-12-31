"""Find failing saved numeric tests across project and stage a complete repair.

Reuses the existing finite arithmetic search. Only unique repairs to all
failing files (1–3) are staged together. Never execute project code.
"""
from natural_chat import fold
from project_audit052 import read_bytes,safe_label
from project_regression059 import inventory
from example_memory059 import checked,key,apply,digest
from example_repair059 import stored,plan,BUSY
import hashlib,json
import negative_lesson065 as negative
BAD="Nie potwierdziłem kompletnego zestawu zapisanych testów projektu. Nie przygotowałem poprawki."
STALE="Projekt, pliki lub zapisane testy zmieniły się od przygotowania grupy. Ponów diagnozę."
def request(text):
    return " ".join(fold(text).split()).rstrip(" .!?") in {
        "napraw bledy z zapisanych testow projektu","znajdz i napraw niezaliczone testy projektu",
        "napraw projekt wedlug zapisanych testow","dopasuj projekt do zapisanych testow"}
def scan(chat):
    w=chat.s.w;project=chat.project_key();raw=stored(chat);data=checked(raw);files=inventory(w)
    if files is None:raise ValueError(BAD)
    snapshots={};edits={};failed=[];blocked=[];tests=0;ok=0
    for path in files:
        if key(project,path) not in data:continue
        source=read_bytes(w,path);snapshots[path]=source
        try:
            text=source.decode("utf-8");metrics={}
            apply(raw,project,"patch",path,None,text,metrics=metrics)
            if not metrics:raise ValueError(BAD)
            tests+=metrics["count"];ok+=metrics["passed"]
            if metrics["passed"]==metrics["count"]:continue
            failed.append(path)
            answer,replacement=plan(raw,project,path,text)
            if replacement is None:blocked.append(path);continue
            edits[path]=replacement
        except (ValueError,TypeError,ArithmeticError,UnicodeError,RecursionError):blocked.append(path)
    if (chat.project_key()!=project or files!=inventory(w) or raw!=stored(chat) or any(read_bytes(w,p)!=b for p,b in snapshots.items())):raise RuntimeError(STALE)
    marker={"project":project,"tests":digest(raw),"files":{p:hashlib.sha256(b).hexdigest() for p,b in snapshots.items()},"edits":{p:digest(t) for p,t in edits.items()}}
    if not snapshots:return "Brak zapisanych testów liczbowych w tym projekcie.",{},marker
    answer=f"Sprawdziłem zapisane niezależne testy w widocznych plikach projektu: pliki {len(snapshots)}, zaliczone {ok}/{tests}; pliki z niezaliczonymi próbami {len(failed)}."
    if blocked:
        return answer+" Nie umiem jednoznacznie poprawić: "+", ".join(map(safe_label,sorted(set(blocked))[:6]))+". Nie przygotowałem częściowej poprawki.",{},marker
    if not failed:return answer+" Nie przygotowałem poprawki, wszystkie sprawdzone próby przechodzą.",{},marker
    if len(edits)>3 or (len(edits)>1 and sum(len(snapshots[p]) for p in edits)>4000):
        return answer+" Zbyt duża grupa. Nie przygotowałem częściowej poprawki.",{},marker
    return answer+f" Znalazłem jedną poprawkę dla każdego z {len(edits)} plików: "+", ".join(map(safe_label,edits))+". Wszystkie zapisane porównywalne próby po propozycji przechodzą. Przejrzyj i zatwierdź zapis; nie uruchomiłem projektu ani nie zmieniłem plików.",edits,marker
class NegativeHold(ValueError):pass
def negative_guard(chat,edits,marker):
    for path,new in edits.items():
        old=read_bytes(chat.s.w,path).decode("utf-8")
        try:
            if negative.blocked(chat,marker["project"],path,old,new):raise NegativeHold(path+": "+negative.BLOCK+" Nie przygotowałem częściowej poprawki.")
        except negative.Unavailable:raise NegativeHold(path+": "+negative.UNAVAILABLE+" Nie przygotowałem częściowej poprawki.") from None
def run(chat):
    w=chat.s.w
    if w.pending or w.groups:return BUSY
    try:
        answer,edits,marker=scan(chat)
        if not edits:return answer
        negative_guard(chat,edits,marker)
        if w.pending or w.groups:raise RuntimeError(STALE)
        if len(edits)==1:
            path=next(iter(edits));old=read_bytes(w,path)
            if hashlib.sha256(old).hexdigest()!=marker["files"][path]:raise RuntimeError(STALE)
            proposal=w.propose(path,edits[path],expected=digest(old.decode("utf-8").replace("\r\n","\n").replace("\r","\n")))
            w.pending[proposal["proposal"]].update(exact_old=digest(old.decode("utf-8")),example_project=marker["project"],project_examples065=marker)
        else:
            rows=w.group_snapshot(list(edits))
            if any(row["old"]!=marker["files"][row["path"]] for row in rows):raise RuntimeError(STALE)
            proposal=w.propose_group(rows,edits)
            for row in w.groups[proposal["proposal"]]:row["project_examples065"]=marker
        # Avoid leaving any newly created draft if the exact evidence shifted.
        try:
            _,again,current=scan(chat)
            if again!=edits or current!=marker:raise RuntimeError(STALE)
            negative_guard(chat,again,current)
        except NegativeHold as e:
            w.pending.pop(proposal["proposal"],None);w.groups.pop(proposal["proposal"],None);return str(e)
        except (ValueError,RuntimeError,OSError,TypeError):
            w.pending.pop(proposal["proposal"],None);w.groups.pop(proposal["proposal"],None);return STALE
        return answer
    except NegativeHold as e:return str(e)
    except RuntimeError:return STALE
    except (ValueError,OSError,TypeError,ArithmeticError,UnicodeError,KeyError,RecursionError):return BAD
def verify(chat,rows):
    marks=[r.get("project_examples065") for r in rows]
    if not any(marks):return
    if any(m!=marks[0] for m in marks) or not marks[0]:raise ValueError(STALE)
    try:_,edits,marker=scan(chat)
    except Exception as e:raise ValueError(STALE) from e
    draft={r["path"]:r.get("new_text",r.get("text")) for r in rows}
    # For single proposal, old exact bytes also rechecked by Workspace.apply.
    if marker!=marks[0] or set(edits)!=set(draft) or any(edits[p].replace("\r\n","\n")!=draft[p].replace("\r\n","\n") for p in edits):raise ValueError(STALE)
    negative_guard(chat,edits,marker)
