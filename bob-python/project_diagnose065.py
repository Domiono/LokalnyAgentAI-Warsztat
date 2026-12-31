"""One coherent snapshot: source evidence + static diagnostics + independent saved tests."""
import ast,hashlib,re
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
    rows=sorted(found,key=lambda r:(-scores.get(r[0],0),r[2],r[0],r[1]))
    out=[f"Diagnoza projektu: {py} plików Python, {gd} GDScript; zapisane próby {tests-failed}/{tests}. Znaleziska: {len(rows)}, niepełne kontrole/niepotwierdzone odwołania: {limited}."]
    for p,line,_,note in rows[:8]:
        out.append(f"{safe_label(p)}"+(f":{line}" if line else "")+" — "+note+".")
    if len(rows)>8:out.append("Pokazuję pierwszych 8 znalezisk.")
    if not rows:out.append("Nie znalazłem potwierdzonego problemu w dostępnych kontrolach.")
    out.append("Priorytet uwzględnia związek pliku z opisanym objawem. To wskazówki, nie potwierdzenie przyczyny. Nie uruchomiłem projektu i nie zmieniłem plików.")
    return "\n".join(out)
def run(chat,text):
    try:
        w=chat.s.w;project=chat.project_key();listing=w.list_inventory();raw=stored(chat)
        paths=set(listing["files"]);selected=sorted(p for p in paths if p.endswith((".py",".gd")))
        if listing["truncated"] or len(selected)>40:return BAD
        marks={};sources={};total=0
        for p in selected:
            b=read_bytes(w,p);total+=len(b)
            if total>2_000_000:return BAD
            sources[p]=b.decode("utf-8-sig");marks[p]=hashlib.sha256(b).digest()
        out=inspect(paths,sources,raw,project,text)
        if project!=chat.project_key() or listing!=w.list_inventory() or raw!=stored(chat) or any(hashlib.sha256(read_bytes(w,p)).digest()!=marks[p] for p in selected):return STALE
        return out
    except (OSError,ValueError,TypeError,UnicodeError,KeyError,sqlite3.Error,RecursionError):return BAD
