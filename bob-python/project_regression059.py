"""Replay explicitly saved arithmetic examples within the current project.

Only inventoried files with a matching saved key are read. A second inventory,
re-read and compare-and-swap precede the update of previously passing flags.
No source, proposal or path is added to the shared test store.
"""
import re
import sqlite3

import example_memory059 as mem
import function_probe059 as probe
from project_audit052 import read_bytes
from natural_chat import fold

PARTIAL="Nie mam pełnego spisu plików. Powtórz testy wybranego pliku, np. „Powtórz testy w math.py”."
EMPTY="W widocznych plikach tego projektu nie znalazłem zapisanych testów liczbowych."
UNREAD="Nie sprawdziłem całego zestawu. Jeden z plików jest niedostępny lub ma inny format. Nie zmieniłem historii wyników."
STALE="Projekt, spis plików albo testy zmieniły się podczas kontroli. Powtórz sprawdzenie."
NOTE="Sprawdziłem zapisane pliki, bez oczekujących poprawek i bez uruchamiania projektu."
PROMPTS={"powtorz zapisane testy projektu","powtorz wszystkie zapisane testy projektu",
         "powtorz testy liczbowe projektu","sprawdz regresje w zapisanych testach",
         "sprawdz wszystkie zapamietane testy w projekcie"}


def request(text):
    if not isinstance(text,str) or len(text)>200:
        return False
    return re.sub(r"^(?:bob,? |prosze )","",re.sub(r"[ \t]+"," ",fold(text).rstrip(" .!?"))) in PROMPTS


def inventory(w):
    listing=w.list_inventory()
    files=sorted(p for p in listing["files"] if probe.safe(p))
    if listing["truncated"] or len(files)>200 or len(set(files))!=len(files):
        return None
    return files


def summary(rows):
    # Regressions first, then other failures and finally the green rows.
    ranked=sorted(rows,key=lambda x:(-x[3],x[1]-x[2],x[0]))
    passed,total,lost=(sum(row[i] for row in rows) for i in (1,2,3))
    answer=[f"Pliki z testami: {len(rows)}. Zaliczone próby: {passed}/{total}. Wcześniej działały, teraz zawodzą: {lost}."]
    for path,ok,n,fail in ranked[:8]:
        line=f"{path} — {ok}/{n}."
        if fail:
            line+=f" Utracone wyniki: {fail}."
        answer.append(line)
    if len(rows)>8:
        answer.append("Pokazuję 8 plików. Podsumowanie obejmuje cały sprawdzony zestaw.")
    if passed<total:
        answer.append(f"Szczegóły pierwszego problemu: „Powtórz testy w {ranked[0][0]}”.")
    answer.append(NOTE)
    return "\n".join(answer)


def run(chat):
    w=chat.s.w
    try:
        project=chat.project_key()
        row=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(mem.KEY,)).fetchone()
        raw=row[0] if row else "{}"
        try:
            data=mem.checked(raw)
        except (ValueError,TypeError,ArithmeticError,RecursionError):
            return mem.CORRUPT
        files=inventory(w)
        if files is None:
            return PARTIAL
        selected=[path for path in files if mem.key(project,path) in data]
        if not selected:
            return EMPTY
        current=raw
        marks={}
        result=[]
        for path in selected:
            source=read_bytes(w,path).decode("utf-8")
            marks[path]=mem.digest(source)
            metrics={}
            explanation,updated=mem.apply(current,project,"run",path,None,source,metrics=metrics)
            if not metrics:
                return explanation if explanation==mem.CORRUPT else UNREAD
            current=updated or current
            result.append((path,metrics["passed"],metrics["count"],metrics["lost"]))
        if (chat.project_key()!=project or files!=inventory(w) or
                any(marks[p]!=mem.digest(read_bytes(w,p).decode("utf-8")) for p in selected)):
            return STALE
        if chat.project_key()!=project:
            return STALE
        answer=summary(result)
        if current!=raw:
            with chat.db:
                count=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",
                                      (current,mem.KEY,raw)).rowcount
                if count!=1:
                    return STALE
        else:
            latest=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(mem.KEY,)).fetchone()
            if not latest or latest[0]!=raw:
                return STALE
        return answer
    except sqlite3.Error:
        return "Nie potwierdziłem zapisu testów. Sprawdź wolne miejsce."
    except (ValueError,TypeError,OSError,ArithmeticError,KeyError,RecursionError):
        return UNREAD
