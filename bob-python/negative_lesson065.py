"""Explicitly rejected arithmetic proposals backed by actual deterministic CSV failures."""
import json,re,sqlite3
from agent import digest
from natural_chat import fold
from program_adapters import safe_path,clean_part
from project_audit052 import read_bytes
from function_probe059 import safe,fresh
from csv_patch_compare063 import compare
import example_repair059 as repair
import example_memory059 as mem
from repair_lesson065 import proof

KEY="negative_lessons065"
LIMIT=40000
BAD="Nie zapisałem odrzucenia. Potrzebuję jednej oczekującej poprawki wzoru i potwierdzonych niezaliczonych testów CSV. Kod i propozycja bez zmian."
BLOCK="Pamiętam, że dokładnie ta poprawka została odrzucona po niezaliczonych testach CSV. Ponownie potwierdziłem tę samą porażkę. Nie powtarzam propozycji."
UNAVAILABLE="Ta poprawka była już odrzucona po niezaliczonych testach CSV, ale teraz nie mogę odczytać tego samego pliku dowodowego. Nie powtarzam propozycji. Udostępnij testy albo jawnie usuń pamięć odrzuconych poprawek dla tego pliku."
class Unavailable(ValueError):pass
DROP="Usunąłem pamięć odrzuconych poprawek dla wybranego pliku. Kod bez zmian."
def csv_safe(path):
    return isinstance(path,str) and bool(re.fullmatch(r"[A-Za-z0-9_./-]{1,140}\.csv",path,re.I)) and all(clean_part(p) for p in path.split("/"))
def request(text):
    if not isinstance(text,str) or len(text)>350:return None
    t=text.strip().rstrip(" .!?")
    m=re.fullmatch(r"(?iu)(?:odrzuć|odrzuc) poprawk[ęe] po testach z (?:pliku )?(.{1,160})",t)
    if m:return ("reject",m[1]) if csv_safe(m[1]) else ("bad",None)
    m=re.fullmatch(r"(?iu)(?:usuń|usun) pamięć odrzuconych poprawek w (?:pliku )?(.{1,185})|usun pamiec odrzuconych poprawek w (?:pliku )?(.{1,185})",t)
    if m:return ("drop",m[1] or m[2]) if safe(m[1] or m[2]) else ("bad",None)
    return None
def load(raw):
    def pairs(v):
        d=dict(v)
        if len(d)!=len(v):raise ValueError(BAD)
        return d
    if type(raw) is not str or len(raw)>LIMIT:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>24:raise ValueError(BAD)
    for k,v in d.items():
        if not mem.SHA.fullmatch(k) or type(v) is not list or len(v)!=5 or any(not isinstance(s,str) or not mem.SHA.fullmatch(s) for s in v[:3]+v[4:]) or not csv_safe(v[3]):raise ValueError(BAD)
    return d
def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(LIMIT+1,KEY)).fetchone()
    return row[0] if row else "{}"
def read_csv(w,path):
    if not csv_safe(path):raise ValueError(BAD)
    p=safe_path(w.root,path,{".csv"})
    with p.open("rb") as f:raw=f.read(80001)
    if len(raw)>80000:raise ValueError(BAD)
    return raw.decode("utf-8-sig")
def failed(path,old,new,csv):
    out=compare(path,old,new,csv)
    m=re.match(r"^Testy poprawki .+?: przed (\d+)/(\d+), po (\d+)/(\d+); poprawione \d+; regresje (\d+); niepotwierdzone (\d+)\.",out)
    return bool(m and int(m[2])==int(m[4]) and int(m[4])>int(m[3]) and int(m[6])==0),out
def row_key(project,path):return digest(project+"\n"+path)
def blocked(chat,project,path,old,new):
    raw=stored(chat)
    row=load(raw).get(row_key(project,path))
    if row is None:return False
    if row[:3]!=[digest(old),digest(new),proof(repair.stored(chat),project,path)[0]]:return False
    try:csv=read_csv(chat.s.w,row[3])
    except (OSError,ValueError,UnicodeError):raise Unavailable(UNAVAILABLE) from None
    if digest(csv)!=row[4]:return False
    answer,_=failed(path,old,new,csv)
    try:second=read_csv(chat.s.w,row[3])
    except (OSError,ValueError,UnicodeError):raise Unavailable(UNAVAILABLE) from None
    if not (raw==stored(chat) and chat.project_key()==project and old==read_bytes(chat.s.w,path).decode("utf-8") and csv==second):raise Unavailable(UNAVAILABLE)
    return answer
def persist(chat,raw,d):
    updated=json.dumps(d,separators=(",",":"));load(updated)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:raise ValueError(BAD)
def handle(chat,command):
    w=chat.s.w
    try:
        mode,arg=command;project=chat.project_key();raw=stored(chat);d=load(raw)
        if mode=="drop":
            k=row_key(project,arg);d.pop(k,None);persist(chat,raw,d);return DROP
        if mode!="reject" or len(w.pending)!=1 or w.groups:raise ValueError(BAD)
        key,row=next(iter(w.pending.items()));path=row["path"]
        if row.get("example_project")!=project or not safe(path) or not fresh(w,row):raise ValueError(BAD)
        old=read_bytes(w,path).decode("utf-8");new=row["text"];tests=repair.stored(chat);csv=read_csv(w,arg)
        evidence,report=failed(path,old,new,csv)
        if not evidence:return BAD+"\n"+report
        k=row_key(project,path)
        if k not in d and len(d)>=24:return "Pamięć odrzuconych poprawek jest pełna (24). "+BAD
        if (chat.project_key()!=project or w.pending.get(key) is not row or not fresh(w,row) or
            old!=read_bytes(w,path).decode("utf-8") or tests!=repair.stored(chat) or csv!=read_csv(w,arg)):raise ValueError(BAD)
        d[k]=[digest(old),digest(new),proof(tests,project,path)[0],arg,digest(csv)]
        persist(chat,raw,d)
        with chat.db:chat.drafts.forget(key)
        w.pending.pop(key)
        return "Odrzuciłem poprawkę i zapamiętałem potwierdzoną porażkę. Kod bez zmian.\n"+report+"\nPamiętam tylko odciski i lokalną ścieżkę zestawu testów, nie wartości ani kod."
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,ArithmeticError,sqlite3.Error,RecursionError):return BAD
