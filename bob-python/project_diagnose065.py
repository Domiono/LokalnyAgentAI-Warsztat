"""One coherent snapshot: source evidence + static diagnostics + independent saved tests."""
import ast,hashlib,re,os
from natural_chat import fold
from project_audit052 import read_bytes,safe_label
from diagnosis_evidence065 import masked
from python_imports052 import IMPORT,FROM
from project_import_audit065 import resolve
from dependencies055 import visible
from python_lexical063 import scan
from gdscript_guard049 import issue
from example_memory059 import checked,key,apply
from example_repair059 import stored
from function_probe059 import safe
import diagnosis,sqlite3
import python_signature_graph073 as signature_graph
import snapshot070,snapshot_windows070
BAD="Nie mam pełnego odczytu projektu w bezpiecznym limicie. Nie potwierdzam całości diagnozy."
STALE="Projekt, pliki albo testy zmieniły się podczas diagnozy. Ponów sprawdzenie."
def request(text):
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if t in ("zdiagnozuj caly projekt","znajdz co sie zepsulo w projekcie","sprawdz co sie zepsulo w projekcie","sprawdz dlaczego projekt nie dziala"):return True
    return bool(re.match(r"^(?:sprawdz|zdiagnozuj) caly projekt[,:]?\s+",t)) and diagnosis.symptom(text)
def inspect(paths,sources,raw,project,task):
    found=[];py=gd=limited=tests=failed=0
    try:data=checked(raw)
    except (ValueError,TypeError,ArithmeticError,RecursionError):data={};limited+=1
    facts=diagnosis.rank_sources(list(sources),sources.__getitem__,task)
    if facts["limited"]:limited+=1
    scores={r["path"]:r["score"] for r in facts["candidates"]+facts["tests"]}
    for p,s in sorted(sources.items()):
        if p.endswith(".py"):
            py+=1;st,line,detail=scan(s)
            if st=="error":found.append((p,line,0,"Błąd leksykalny Python: "+detail))
            else:
                try:ast.parse(s)
                except SyntaxError as e:found.append((p,e.lineno or 0,0,"Parser Python odrzucił składnię"))
                except (ValueError,RecursionError):limited+=1
            if "\\\n" in s.replace("\r\n","\n").replace("\r","\n"):limited+=1
            else:
                for i,row in enumerate(masked(s,".py"),1):
                    if i>5000:limited+=1;break
                    m=IMPORT.fullmatch(row) or FROM.fullmatch(row)
                    if m and visible(m[1]):
                        state,base=resolve(paths,p,m[1])
                        if state=="missing":found.append((p,i,1,"Brak widocznego modułu "+safe_label(base)))
                        elif state in ("unknown","ambiguous"):limited+=1
                    elif row.strip().startswith(("from ","import ")):limited+=1
        else:
            gd+=1;problem=issue(s)
            if problem:found.append((p,0,0,"Ograniczona kontrola GDScript: "+problem))
            else:limited+=1
        if safe(p) and key(project,p) in data:
            metrics={}
            try:apply(raw,project,"patch",p,None,s,metrics=metrics)
            except (ValueError,TypeError,ArithmeticError,RecursionError):pass
            if not metrics:limited+=1
            else:
                tests+=metrics["count"];bad=metrics["count"]-metrics["passed"];failed+=bad
                if bad:found.append((p,0,2,f"Nie przechodzi {bad}/{metrics['count']} zapisanych prób liczbowych"))
    graph=signature_graph.inspect_sources(paths,sources)
    for row in graph["findings"]:
        found.append((row["path"],row["line"],3,"Konflikt argumentów z deklaracją "+safe_label(row["target"])+":"+str(row["decl"])+" ("+safe_label(row["function"])+"): "+"; ".join(signature_graph.issue_text(x) for x in row["issues"])))
    limited+=graph["unresolved"]+graph["unsupported_modules"]+int(graph["limited"])
    rows=sorted(found,key=lambda r:(-scores.get(r[0],0),r[2],r[0],r[1]))
    out=[f"Diagnoza projektu: {py} plików Python, {gd} GDScript; zapisane próby {tests-failed}/{tests}. Znaleziska: {len(rows)}, niepełne kontrole/niepotwierdzone odwołania: {limited}."]
    for p,line,_,note in rows[:8]:
        out.append(f"{safe_label(p)}"+(f":{line}" if line else "")+" — "+note+".")
    if len(rows)>8:out.append("Pokazuję pierwszych 8 znalezisk.")
    if not rows:out.append("Nie znalazłem potwierdzonego problemu w dostępnych kontrolach.")
    if py:
        out.append(f"Powiązane wywołania Python: sprawdzone {graph['checked']}, pominięte/niejednoznaczne {graph['unresolved']}, pliki poza zakresem {graph['unsupported_modules']}. To statyczne konflikty z widoczną deklaracją, nie dowód rzeczywistej przyczyny awarii.")
    out.append("Priorytet uwzględnia związek pliku z opisanym objawem. To wskazówki, nie potwierdzenie przyczyny. Nie uruchomiłem projektu i nie zmieniłem plików.")
    return "\n".join(out)
def run(chat,text):
    try:
        w=chat.s.w;project=chat.project_key();root=w.root
        # Workspace stores a canonical selected path. Bind its current identity
        # before inventory; never reselect a replaced symlink target.
        if root.resolve(strict=True)!=root:return BAD
        def identity(p):
            st=p.stat(follow_symlinks=False);return (st.st_dev,st.st_ino)
        root_id=identity(root);listing=w.list_inventory();raw=stored(chat)
        if chat.s.w is not w or root.resolve(strict=True)!=root or identity(root)!=root_id or project!=chat.project_key():return STALE
        paths=set(listing["files"]);selected=sorted(p for p in paths if p.endswith((".py",".gd")))
        if listing["truncated"] or len(selected)>40:return BAD
        reader=snapshot_windows070.permitted if os.name=="nt" else snapshot070.permitted
        marks={};sources={};total=0
        for p in selected:
            b,mark=reader(root,p,limit=80000,expected_root=root_id);total+=len(b)
            if total>2_000_000:return BAD
            sources[p]=b.decode("utf-8-sig");marks[p]=mark
        out=inspect(paths,sources,raw,project,text)
        def current():return chat.s.w is w and w.root.resolve(strict=True)==root and identity(root)==root_id and project==chat.project_key() and listing==w.list_inventory() and raw==stored(chat)
        if not current():return STALE
        try:
            if any(reader(root,p,limit=80000,expected_root=root_id)[1]!=marks[p] for p in selected) or not current():return STALE
        except (OSError,ValueError):return STALE
        return out
    except (OSError,ValueError,TypeError,UnicodeError,KeyError,sqlite3.Error,RecursionError):return BAD
