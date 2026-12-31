"""Approval-time independent saved-case guard, no project execution or test-history update."""
from example_memory059 import checked,key,apply
from example_repair059 import stored
from function_probe059 import safe,fresh
from project_audit052 import read_bytes,safe_label
from project_group import verify
import sqlite3

STALE="Projekt, poprawka albo zapisane testy zmieniły się podczas kontroli. Zapis zatrzymany."
UNAVAILABLE=" Nie potwierdziłem automatycznej kontroli zapisanych testów; zapis nie jest potwierdzeniem działania."
def evaluate(raw,project,before,after):
    try:data=checked(raw)
    except (ValueError,TypeError,ArithmeticError,RecursionError):return False,UNAVAILABLE
    tested=missing=unknown=lost=0;bad=[]
    for p,new in sorted(after.items()):
        if not safe(p) or key(project,p) not in data:missing+=1;continue
        if p not in before:unknown+=1;continue
        a,b={},{}
        try:
            apply(raw,project,"patch",p,None,before[p],metrics=a)
            apply(raw,project,"patch",p,None,new,metrics=b)
        except (ValueError,TypeError,ArithmeticError,RecursionError):pass
        if not a or not b or a["count"]!=b["count"]:unknown+=1;continue
        tested+=a["count"];n=(a["mask"]&~b["mask"]).bit_count()
        if n:lost+=n;bad.append(f"{safe_label(p)}: {n}")
    if lost:return True,f"Zatrzymałem zapis: potwierdzone regresje zapisanych prób: {lost}. "+", ".join(bad)+". Popraw propozycję; pliki pozostały bez zmian."
    return False,f" Automatyczna kontrola zapisanych prób: {tested} porównanych, brak potwierdzonej regresji; pliki bez prób {missing}, nieporównywalne {unknown}. To nie test całej aplikacji."
def guard(chat,rows,group=False):
    if any(r.get("undo") for r in rows):return False,""
    w=chat.s.w
    def still_draft():
        return any(v is rows for v in w.groups.values()) if group else any(v is rows[0] for v in w.pending.values())
    try:
        if not still_draft():raise RuntimeError(STALE)
        project=chat.project_key();raw=stored(chat)
        try:data=checked(raw)
        except (ValueError,TypeError,ArithmeticError,RecursionError):return False,UNAVAILABLE
        after={r["path"]:r["new_text" if group else "text"] for r in rows}
        before={};marks={}
        for r in rows:
            p=r["path"]
            if not safe(p) or key(project,p) not in data:continue
            if group:
                try:verify(w,r)
                except (ValueError,OSError) as exc:raise RuntimeError(STALE) from exc
            elif r.get("old") and not fresh(w,r):raise RuntimeError(STALE)
            if not group and not r.get("old"):continue
            try:
                marks[p]=read_bytes(w,p);before[p]=marks[p].decode("utf-8")
            except (OSError,ValueError,UnicodeError):continue
        outcome=evaluate(raw,project,before,after)
        if not still_draft() or project!=chat.project_key() or raw!=stored(chat) or after!={r["path"]:r["new_text" if group else "text"] for r in rows} or any(read_bytes(w,p)!=b for p,b in marks.items()):raise RuntimeError(STALE)
        return outcome
    except RuntimeError as e:raise ValueError(STALE) from e
    except sqlite3.Error:return False,UNAVAILABLE
