"""Read-only project-wide saved-example regression gate over staged replacements."""
from natural_chat import fold
from project_audit052 import read_bytes,safe_label
from function_probe059 import safe,fresh
from example_memory059 import KEY,key,checked,apply
from project_regression059 import inventory
from project_group import verify
import sqlite3

BAD="Nie mam jednej aktualnej poprawki lub jednej grupy poprawek w tym projekcie."
STALE="Projekt, pliki, poprawka albo zapisane testy zmieniły się podczas kontroli. Powtórz sprawdzenie."
PARTIAL="Nie mam pełnego spisu plików. Nie potwierdzam projektu."
def request(t):
    return " ".join(fold(t).split()).rstrip(" .!?") in {
        "przetestuj cala poprawke przed zapisem","sprawdz cala poprawke przed zapisem",
        "powtorz wszystkie testy przed zapisem","przetestuj cala grupe poprawek",
        "sprawdz regresje calej poprawki"}
def report(raw,project,sources,overlay):
    data=checked(raw)
    before=after=total=gain=lost=0
    unverified=[];untested=[];out=[];checked_paths=set()
    for path,source in sorted(sources.items()):
        if not safe(path) or key(project,path) not in data:continue
        checked_paths.add(path)
        a,b={},{}
        try:
            apply(raw,project,"patch",path,None,source,metrics=a)
            if path in overlay:apply(raw,project,"patch",path,None,overlay[path],metrics=b)
            else:b=a
        except (ValueError,TypeError,ArithmeticError,RecursionError):pass
        if not a or not b or a["count"]!=b["count"]:
            unverified.append(path);continue
        n=a["count"];g=(b["mask"]&~a["mask"]).bit_count();l=(a["mask"]&~b["mask"]).bit_count()
        before+=a["passed"];after+=b["passed"];total+=n;gain+=g;lost+=l
        if path in overlay or l:
            out.append((l,path,f"{safe_label(path)}: przed {a['passed']}/{n}, po {b['passed']}/{n}; naprawione {g}; regresje {l}."))
    untested=sorted(set(overlay)-checked_paths)
    answer=[f"Testy całej poprawki: pliki zmieniane {len(overlay)}; przed {before}/{total}, po {after}/{total}; naprawione {gain}; regresje {lost}; niepotwierdzone pliki {len(unverified)}; zmieniane bez zapisanych testów {len(untested)}."]
    answer.extend(row[2] for row in sorted(out,key=lambda r:(-r[0],r[1]))[:10])
    if unverified:answer.append("Nieporównywalne testy: "+", ".join(map(safe_label,unverified[:8]))+".")
    if untested:answer.append("Brak zapisanych przypadków: "+", ".join(map(safe_label,untested[:8]))+".")
    if lost or unverified or untested or not total or after<total:
        answer.append("Nie zalecam zapisu wyłącznie na podstawie tych wyników.")
    answer.append("Sprawdziłem zapisane niezależne wzory liczbowe w obecnej wersji i z propozycją w pamięci, nie uruchamiałem projektu. Nie zapisałem zmian ani historii testów.")
    return "\n".join(answer)
def run(chat):
    w=chat.s.w
    import project_patch_signatures078 as signatures
    if signatures.applies(w):return signatures.run(chat,report,bad=BAD,stale=STALE,partial=PARTIAL)
    def snapshot():
        if len(w.pending)==1 and not w.groups:
            draft=next(iter(w.pending.values()))
            if not fresh(w,draft):raise RuntimeError(STALE)
            return draft,{draft["path"]:draft["text"]},{draft["path"]:read_bytes(w,draft["path"])}
        if not w.pending and len(w.groups)==1:
            group=next(iter(w.groups.values()))
            try:
                for row in group:verify(w,row)
            except (OSError,ValueError):raise RuntimeError(STALE)
            return group,{r["path"]:r["new_text"] for r in group},{r["path"]:r["original"] for r in group}
        raise ValueError(BAD)
    def test_data():
        row=chat.db.execute("SELECT substr(value,1,32769) FROM chat_options WHERE name=?",(KEY,)).fetchone()
        return row[0] if row else "{}"
    try:
        project=chat.project_key();draft,overlay,originals=snapshot();raw=test_data()
        data=checked(raw);files=inventory(w)
        if files is None:return PARTIAL
        selected={}
        for path in files:
            if key(project,path) in data:selected[path]=read_bytes(w,path)
        answer=report(raw,project,{p:b.decode("utf-8") for p,b in selected.items()},overlay)
        current,after,current_originals=snapshot()
        if chat.project_key()!=project or current is not draft or after!=overlay or current_originals!=originals or test_data()!=raw or files!=inventory(w) or any(read_bytes(w,p)!=b for p,b in selected.items()):return STALE
        return answer
    except RuntimeError:return STALE
    except (ValueError,OSError,TypeError,UnicodeError,KeyError,sqlite3.Error,RecursionError):return BAD
