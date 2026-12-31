"""Conservative repair of one missing known-package import from a natural symptom."""
import ast,re,hashlib
from natural_chat import fold
from project_audit052 import read_bytes,safe_label
from project_import_audit065 import resolve
from python_local_import064 import check
from diagnosis_evidence065 import masked,tokens
from agent import digest
STALE="Projekt, import albo pliki zastępcze zmieniły się podczas diagnozy. Ponów polecenie."
HOLD="Potwierdziłem brak lokalnego modułu, ale nie znalazłem jednej bezpiecznej zamiany. Nie zmieniłem projektu."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,63}"
DECL=re.compile(r"from (\.*"+ID+r"(?:\."+ID+r")*) import ("+ID+r"(?: as "+ID+r")?(?: *, *"+ID+r"(?: as "+ID+r")?){0,7})( *#.*)?")
def request(text):
    t=fold(text)
    return len(text)<=300 and bool(re.search(r"\b(?:importu?|modulu?|modulow|modulenotfounderror|importerror)\b",t)) and bool(re.search(r"\b(?:napraw|popraw|ogarnij|zaradz|usun blad)\b",t))
def select(paths,sources):
    missing=[]
    for p,s in sources.items():
        clean=masked(s,".py")
        for i,(raw,line) in enumerate(zip(s.splitlines(),clean),1):
            m=DECL.fullmatch(raw)
            if not m or not line.strip().startswith("from ") or "." not in m[1]:continue
            state,base=resolve(paths,p,m[1])
            if state=="missing":missing.append((p,i,m,base))
    if not missing:return None
    if len(missing)!=1:return HOLD,None,None,None
    p,i,m,base=missing[0];source=sources[p];parent=base.rpartition("/")[0];init=parent+"/__init__.py"
    if not parent or init not in sources or any(k in sources[init] for k in ("__path__","__getattr__","extend_path")):return HOLD,None,None,None
    names=[v.strip().split(" as ")[0] for v in m[2].split(",")]
    if len(names)!=len(set(names)):return HOLD,None,None,None
    try:
        tree=check(source)
        node=[n for n in tree.body if isinstance(n,ast.ImportFrom) and n.lineno==i]
        level=len(m[1])-len(m[1].lstrip("."))
        if len(node)!=1 or node[0].module!=m[1].lstrip(".") or node[0].level!=level or [n.name for n in node[0].names]!=names:return HOLD,None,None,None
        if sum(isinstance(n,ast.ImportFrom) and n.module==node[0].module and n.level==level for n in ast.walk(tree))!=1:return HOLD,None,None,None
        candidates=[]
        for q,body in sources.items():
            if q==p or q==init or q.rpartition("/")[0]!=parent:continue
            if not re.fullmatch(ID+r"\.py",q.rpartition("/")[2]):continue
            other=check(body);found=set()
            for n in other.body:
                if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and not n.decorator_list and n.name in names:
                    if n.name in found:raise ValueError(HOLD)
                    found.add(n.name)
                elif any((isinstance(x,ast.Name) and x.id in names) or (isinstance(x,ast.alias) and (x.asname or x.name.split(".")[0]) in names) for x in ast.walk(n)):raise ValueError(HOLD)
            if set(names)==found:
                if any(x.startswith(q[:-3]+"/") for x in paths):raise ValueError(HOLD)
                candidates.append(q)
        if len(candidates)!=1:return HOLD,None,None,None
        q=candidates[0];newbase=q.rpartition("/")[2][:-3];newmodule=m[1][:m[1].rfind(".")+1]+newbase
        lines=source.splitlines(keepends=True);old=lines[i-1];lines[i-1]=old[:m.start(1)]+newmodule+old[m.end(1):];new="".join(lines)
        node[0].module=newmodule.lstrip(".")
        if ast.dump(tree)!=ast.dump(check(new)):return HOLD,None,None,None
        return f"Znalazłem brak lokalnego modułu w {safe_label(p)}:{i}. Jedyny plik w tym pakiecie z wymaganymi definicjami to {safe_label(q)}. Przygotowałem zmianę importu {m[1]} → {newmodule} z zachowaniem nazw i aliasów. Składnia sprawdzona; nie uruchomiłem projektu ani nie potwierdziłem zachowania. Zatwierdź zapis.",p,new,q
    except (ValueError,SyntaxError,RecursionError):return HOLD,None,None,None
def scan(chat):
    w=chat.s.w;project=chat.project_key();listing=w.list_inventory();paths=set(listing["files"])
    selected=sorted(p for p in paths if p.endswith(".py"))
    if listing["truncated"] or len(selected)>48:return None
    sources={};marks={};size=0
    for p in selected:
        b=read_bytes(w,p);size+=len(b)
        if size>2_000_000:return None
        sources[p]=b.decode("utf-8");marks[p]=hashlib.sha256(b).hexdigest()
    result=select(paths,sources)
    if result is None:return None
    answer,p,new,q=result
    if project!=chat.project_key() or listing!=w.list_inventory() or any(hashlib.sha256(read_bytes(w,p)).hexdigest()!=h for p,h in marks.items()):raise RuntimeError(STALE)
    marker={"project":project,"inventory":digest(str(listing)),"files":marks,"path":p,"new":digest(new) if new else None,"replacement":q}
    return answer,p,new,marker
def handle(chat):
    w=chat.s.w
    if w.pending or w.groups:return None
    found=None
    try:
        found=scan(chat)
        if found is None:return None
        answer,p,new,marker=found
        if new is None:return answer
        old=read_bytes(w,p)
        if hashlib.sha256(old).hexdigest()!=marker["files"][p]:raise RuntimeError(STALE)
        proposal=w.propose(p,new,expected=digest(old.decode("utf-8").replace("\r\n","\n").replace("\r","\n")))
        k=proposal["proposal"]
        try:
            if scan(chat)!=found:raise RuntimeError(STALE)
        except Exception:
            w.pending.pop(k,None);raise
        w.pending[k].update(exact_old=digest(old.decode("utf-8")),package_import066=marker)
        return answer
    except RuntimeError:return STALE
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError):return HOLD if found else None
def verify(chat,row):
    marker=row.get("package_import066")
    if marker is None:return
    try:
        if marker.get("kind")=="symbol068":
            import coding_structure068
            live=coding_structure068.scan(chat,marker["goal"],True)
        else:live=scan(chat)
    except Exception as e:raise ValueError(STALE) from e
    if live is None or live[3]!=marker or live[1]!=row.get("path") or live[2]!=row.get("text"):raise ValueError(STALE)

    if row.get("coding_structure068"):
        import negative_lesson065 as negative
        if negative.blocked(chat,marker["project"],row["path"],read_bytes(chat.s.w,row["path"]).decode("utf8"),row["text"]):raise ValueError(negative.BLOCK)
