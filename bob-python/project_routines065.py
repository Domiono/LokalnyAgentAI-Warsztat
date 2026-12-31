"""Named project-local read-only routines. Revalidate each bounded user step via
the same read-only plan on every use. No speculative execution, model or writes."""
import json,re,sqlite3
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import clean_part
import readonly_batch065 as batch

KEY="project_routines065"
LIMIT=100000
BAD=("Nie zapisałem ani nie wykonałem rutyny. Wybierz 2–6 obsługiwanych lokalnych odczytów, "
     "w tym co najmniej jeden plik projektu. Oddziel kroki średnikami; np. „Zapisz rutynę Przegląd: "
     "Podsumuj kolumnę Cena w pliku dane.csv; Sprawdź duplikaty kluczy w pliku config.json”.")
MISSING="Nie mam rutyny o tej nazwie w wybranym projekcie."
STALE="Projekt lub zapisane kroki zmieniły się podczas odczytu. Nie kontynuuję."
NAME=r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,39}"
SHA=re.compile("[a-f0-9]{64}")

def valid(name):
    return (type(name) is str and name==name.strip() and bool(re.fullmatch(NAME,name)) and not sensitive(name)
            and scrub(name)==name and " ".join(name.split())==name)
def key(name):return fold(name)

def request(text):
    if not isinstance(text,str) or len(text)>1500:return None
    t=text.strip()
    m=re.fullmatch(r"(?isu)(zapisz|zapamiętaj|zapamietaj|zastąp|zastap)\s+rutyn[ęe]\s+(.{1,40}?)\s*:\s*(.+)",t)
    if m:
        name=" ".join(m[2].strip().split())
        rows=batch.request("Wykonaj po kolei: "+m[3])
        return ("replace" if fold(m[1])=="zastap" else "save",name,list(rows) if rows else [])
    if " ".join(fold(t).split()).rstrip(" .!?") in ("pokaz rutyny projektu","jakie rutyny pamietasz","lista rutyn projektu"):
        return "list",None,None
    m=re.fullmatch(r"(?iu)(uruchom|wykonaj|pokaż|pokaz|usuń|usun)\s+rutyn[ęe]\s+(.{1,40}?)[?!]?",t.rstrip("."))
    if m:
        act={"uruchom":"run","wykonaj":"run","pokaz":"show","usun":"drop"}[fold(m[1])]
        return act," ".join(m[2].strip().split()),None
    return None

def checked_plan(rows):
    if (type(rows) is not list or not 2<=len(rows)<=6 or sum(len(s) for s in rows if isinstance(s,str))>1400
            or any(type(s) is not str or not 1<=len(s)<=240 or s!=s.strip() or "@" in s
                   or any(ord(c)<32 or ord(c)==127 for c in s) for s in rows)):raise ValueError(BAD)
    prepared,error=batch.plan(rows)
    if error or not prepared or all(step[0]=="everyday" for step in prepared):raise ValueError(BAD)
    for kind,args,_ in prepared:
        if kind=="everyday":continue
        if kind not in ("csv","json","hash","glb"):raise ValueError(BAD)
        p=args[0]
        if (type(p) is not str or not re.fullmatch(r"[A-Za-z0-9_./ -]{1,160}",p)
                or not all(clean_part(part) for part in p.split("/"))):raise ValueError(BAD)
    return prepared

def load(raw):
    def pairs(v):
        x=dict(v)
        if len(x)!=len(v):raise ValueError(BAD)
        return x
    if type(raw) is not str or len(raw)>LIMIT:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>8:raise ValueError(BAD)
    for k,routines in d.items():
        if not SHA.fullmatch(k) or type(routines) is not dict or len(routines)>6:raise ValueError(BAD)
        for label,row in routines.items():
            if type(row) is not list or len(row)!=3 or not valid(row[0]) or key(row[0])!=label:raise ValueError(BAD)
            prepared=checked_plan(row[1])
            if row[2]!=[step[0] for step in prepared]:raise ValueError(BAD)
    return d

def apply(raw,project,command):
    d=load(raw)
    if not SHA.fullmatch(project):raise ValueError(BAD)
    act,name,rows=command
    routines=d.get(project,{})
    if act=="list":
        out=["Rutyny wybranego projektu: "+str(len(routines))]
        for _,(label,steps,_) in sorted(routines.items()):out.append("• "+label+" — "+str(len(steps))+" kroków")
        return "\n".join(out)+"\nNie uruchamiam ich w tle. Napisz „Uruchom rutynę [nazwa]”.",None,None
    if not valid(name):raise ValueError(BAD)
    label=key(name);old=routines.get(label)
    if act in ("save","replace"):
        if old is not None and act=="save":return "Taka rutyna już istnieje. Użyj „Zastąp rutynę "+old[0]+": …”.",None,None
        if old is None and act=="replace":return MISSING,None,None
        prepared=checked_plan(rows)
        if old is None and (len(routines)>=6 or project not in d and len(d)>=8):raise ValueError(BAD)
        routines[label]=[name,rows,[p[0] for p in prepared]];d[project]=routines
        answer="Zapisałem rutynę "+name+": "+str(len(rows))+" zatwierdzonych lokalnych odczytów. Nie uruchomiłem jej."
    else:
        if old is None:return MISSING,None,None
        if act=="show":return "Rutyna "+old[0]+":\n"+"\n".join(f"{i}. {v}" for i,v in enumerate(old[1],1))+"\nJeszcze nie uruchamiam.",None,None
        if act=="run":return old[0],None,checked_plan(old[1])
        if act!="drop":raise ValueError(BAD)
        del routines[label]
        if routines:d[project]=routines
        else:d.pop(project,None)
        answer="Usunąłem rutynę "+old[0]+". Pliki bez zmian."
    updated=json.dumps(d,ensure_ascii=False,separators=(",",":"));load(updated)
    return answer,updated,None

def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(LIMIT+1,KEY)).fetchone()
    return row[0] if row else "{}"

def handle(chat,command):
    try:
        project=chat.project_key()
        raw=stored(chat)
        answer,updated,prepared=apply(raw,project,command)
        if prepared:
            result,_,_=batch.execute(chat.s.w,prepared)
            answer="Wykonałem rutynę "+answer+" na aktualnych danych.\n"+result
        if chat.project_key()!=project or stored(chat)!=raw:return STALE
        if updated is not None:
            with chat.db:
                chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
                count=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount
                if count!=1:return STALE
        return answer
    except (ValueError,OSError,TypeError,UnicodeError,sqlite3.Error,RecursionError):return BAD
