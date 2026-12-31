"""Static project-wide import locations for conventional Python packages."""
import hashlib
from pathlib import PurePosixPath
from natural_chat import fold
from python_imports052 import IMPORT,FROM,options
from diagnosis_evidence065 import masked
from project_audit052 import safe_label,read_bytes
from dependencies055 import visible
BAD="Nie mam pełnego spisu lub odczytu projektu. Nie potwierdzam brakujących modułów."
STALE="Projekt zmienił się podczas kontroli. Powtórz audyt importów."
def request(t):
    return fold(t).strip(" .?!") in {"sprawdz brakujace lokalne importy python","sprawdz importy calego projektu python","znajdz brakujace moduly w projekcie python"}
def resolve(paths,path,module):
    folder=str(PurePosixPath(path).parent)
    if folder==".":folder=""
    relative=module.startswith(".")
    part=module.lstrip(".").replace(".","/")
    if relative:
        base=folder
        for _ in range(len(module)-len(module.lstrip("."))):
            if not base or base+"/__init__.py" not in paths:return "unknown",None
            if _<len(module)-len(module.lstrip("."))-1:base=base.rpartition("/")[0]
        bases=[base]
    else:
        top=part.split("/")[0]
        bases=[b for b in ("","src") if (b+"/" if b else "")+top+"/__init__.py" in paths]
        if len(bases)>1:return "ambiguous",None
        if not bases:
            candidates=[p for p in options(path,module) if p in paths]
            src="src/"+part
            candidates.extend(p for p in (src+".py",src+"/__init__.py") if p in paths and p not in candidates)
            return ("found",candidates[0]) if len(candidates)==1 else ("ambiguous",None) if candidates else ("unknown",None)
        if top+".py" in paths or "src/"+top+".py" in paths:return "ambiguous",None
    base=(bases[0]+"/" if bases[0] else "")+part
    candidates=[p for p in (base+".py",base+"/__init__.py") if p in paths]
    if len(candidates)>1:return "ambiguous",None
    if candidates:return "found",candidates[0]
    # Namespace packages and binary extension modules may exist even without .py.
    if any(p.startswith(base+"/") or p.startswith(base+".") for p in paths):return "unknown",None
    return "missing",base
def inspect(paths,sources):
    counts=dict(found=0,missing=0,unknown=0,ambiguous=0,limited=0);issues=[]
    for path,body in sorted(sources.items()):
        if "\\\n" in body.replace("\r\n","\n").replace("\r","\n"):
            counts["limited"]+=1;continue
        for i,line in enumerate(masked(body,".py"),1):
            if i>5000:counts["limited"]+=1;break
            m=IMPORT.fullmatch(line) or FROM.fullmatch(line)
            if not m:
                if line.strip().startswith(("import ","from ")) or "import_module(" in line:counts["limited"]+=1
                continue
            mod=m[1]
            if not visible(mod):counts["limited"]+=1;continue
            kind,base=resolve(paths,path,mod);counts[kind]+=1
            if kind=="missing" and len(issues)<12:issues.append(f"{safe_label(path)}:{i} — brak {safe_label(base)}.py lub {safe_label(base)}/__init__.py w widocznym pakiecie.")
    return counts,issues
def report(counts,issues,n):
    c=counts
    return f"Audyt importów lokalnych Python: {n} plików. Powiązane {c['found']}, braki w widocznym pakiecie: {c['missing']}, niepotwierdzone zewnętrzne lub inne: {c['unknown']}, niejednoznaczne: {c['ambiguous']}, pominięte deklaracje: {c['limited']}."+"\n"+"\n".join(issues)+"\nTylko proste importy najwyższego poziomu z widocznych pakietów lub układu src. Nie sprawdzałem instalacji bibliotek, symboli ani wykonania. Nie zmieniłem projektu."
LOW="Przerwałem audyt importów: system zgłasza bardzo mało wolnego RAM-u. Nie potwierdzam częściowego wyniku. Zamknij inne aplikacje i spróbuj ponownie."
class Pressure(Exception):pass
def guard_memory068():
    from model_profiles import available_windows_ram
    available=available_windows_ram()
    if available is not None and 0<=available<=384*1024*1024:raise Pressure()
def run(chat):
    try:
        guard_memory068();w=chat.s.w;key=chat.project_key();listing=w.list_inventory();paths=set(listing["files"]);py=sorted(p for p in paths if p.endswith(".py"))
        if listing["truncated"] or len(py)>60:return BAD
        marks={};sources={};total=0
        for p in py:
            guard_memory068();raw=read_bytes(w,p);total+=len(raw)
            if total>2_000_000:return BAD
            sources[p]=raw.decode("utf-8-sig");marks[p]=hashlib.sha256(raw).digest()
        guard_memory068();c,issues=inspect(paths,sources);sources.clear()
        guard_memory068()
        if key!=chat.project_key() or listing!=w.list_inventory():return STALE
        for p in py:
            guard_memory068()
            if hashlib.sha256(read_bytes(w,p)).digest()!=marks[p]:return STALE
        guard_memory068()
        if key!=chat.project_key() or listing!=w.list_inventory():return STALE
        guard_memory068();return report(c,issues,len(py))
    except Pressure:return LOW
    except (OSError,ValueError,TypeError,UnicodeError,KeyError):return BAD
