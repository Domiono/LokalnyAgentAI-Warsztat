"""User-owned domain names for exact project files, never executable instructions."""
import json,re,sqlite3
from pathlib import Path
from agent import digest
from natural_chat import fold
from project_read import scrub
from personal_memory import sensitive
from program_adapters import safe_path,clean_part
from project_routines065 import SHA,valid
import project_context059 as local

KEY="project_vocabulary065"
LIMIT=60000
BAD="Nie potwierdziłem nazwy modułu. Wskaż dokładny istniejący plik kodu i krótką nazwę bez poufnych danych."
MISSING="Nie znam tej nazwy modułu w wybranym projekcie. Możesz napisać „Nazwij plik Player.gd jako sterowanie gracza”."
STALE="Plik przypisany do modułu jest niedostępny lub niezweryfikowany. Nie szukam zamiennika. Wskaż poprawny plik ponownie."
CHANGED="Plik zmienił się od nadania nazwy; pokazuję bieżącą wersję z tej samej ścieżki."
RESERVED={"ten","ten plik","znaleziony","znaleziony plik","tego pliku","projekt","projektu","pliki"}
EXTS={".py",".gd",".json",".js",".ts",".html",".css",".md",".txt",".java",".kt",".cpp",".h",".c",".cs"}
def label_ok(name):
    return valid(name) and bool(re.search(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]",name)) and fold(name) not in RESERVED
def path_ok(path):
    return (isinstance(path,str) and bool(re.fullmatch(r"[A-Za-z0-9_./ -]{1,160}",path))
            and len(path.split("/"))<=8 and all(clean_part(p) for p in path.split("/")) and Path(path).suffix.lower() in EXTS
            and not sensitive(path) and scrub(path)==path)
def request(text):
    if not isinstance(text,str) or len(text)>400 or "\n" in text or "\r" in text:return None
    t=text.strip().rstrip(" .!?")
    m=re.fullmatch(r"(?iu)(nazwij|przypisz|zmień|zmien) plik (.{1,160}?) jako (.{1,40})",t)
    if m:return ("replace" if fold(m[1])=="zmien" else "save",m[3],m[2],0,0)
    m=re.fullmatch(r"(?iu)(?:zapamiętaj|zapamietaj|zastąp|zastap) nazw[ęe] modu[łl]u (.{1,40}?) jako plik (.{1,160})",t)
    if m:return ("replace" if fold(t).startswith("zastap") else "save",m[1],m[2],0,0)
    m=re.fullmatch(r"(?iu)(?:usuń|usun) nazw[ęe] modu[łl]u (.{1,40})",t)
    if m:return "drop",m[1],None,0,0
    m=re.fullmatch(r"(?iu)(?:pokaż|pokaz|odczytaj) kod modu[łl]u (.{1,40})",t)
    if m:return "read",m[1],None,1,40
    cmd=local.request(t,None)
    if cmd and cmd[0] in ("read","range") and cmd[1] and label_ok(cmd[1]):
        return cmd[0],cmd[1],None,cmd[2],cmd[3]
    return None
def load(raw):
    def pairs(v):
        d=dict(v)
        if len(d)!=len(v):raise ValueError(BAD)
        return d
    if type(raw) is not str or len(raw)>LIMIT:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>8:raise ValueError(BAD)
    for project,rows in d.items():
        if not SHA.fullmatch(project) or type(rows) is not dict or len(rows)>12:raise ValueError(BAD)
        for k,r in rows.items():
            if type(r) is not list or len(r)!=3 or not label_ok(r[0]) or k!=fold(r[0]) or not path_ok(r[1]) or not isinstance(r[2],str) or not SHA.fullmatch(r[2]):raise ValueError(BAD)
    return d
def source(w,path):
    if not path_ok(path):raise ValueError(BAD)
    p=safe_path(w.root,path,EXTS)
    with p.open("rb") as f:raw=f.read(80001)
    if len(raw)>80000:raise ValueError(BAD)
    txt=raw.decode("utf-8")
    if not txt.strip() or "\0" in txt or scrub(txt)!=txt:raise ValueError(BAD)
    return raw
def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(LIMIT+1,KEY)).fetchone()
    return row[0] if row else "{}"
def persist(chat,raw,d):
    updated=json.dumps(d,ensure_ascii=False,separators=(",",":"));load(updated)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:raise ValueError(BAD)
def handle(chat,cmd):
    w=chat.s.w
    try:
        mode,name,path,start,end=cmd
        if not label_ok(name):return BAD,None
        raw=stored(chat);d=load(raw);project=chat.project_key()
        if not SHA.fullmatch(project):raise ValueError(BAD)
        rows=d.get(project,{});k=fold(name);old=rows.get(k)
        if mode in ("read","range"):
            if old is None:return MISSING,None
            label,path,prior=old
            try:
                content=source(w,path)
                answer,anchor=local.run(w,project,(mode,path,start,end),None)
                if (source(w,path)!=content or raw!=stored(chat) or project!=chat.project_key()
                    or anchor and anchor.get("revision")!=local._revision(project,path,content)):raise ValueError(STALE)
            except (OSError,ValueError,TypeError,UnicodeError):return STALE,None
            header=f"Rozpoznałem moduł {label}: {path}.\n"
            if digest(content.decode("utf-8"))!=prior:header+=CHANGED+"\n"
            return header+answer,anchor
        if mode=="drop":
            if old is None:return MISSING,None
            del rows[k]
            if not rows:d.pop(project,None)
            answer="Usunąłem nazwę modułu. Plik bez zmian."
        else:
            if mode not in ("save","replace") or not path_ok(path):return BAD,None
            if old is not None and mode=="save":return "Ta nazwa już istnieje. Użyj „Zmień plik [ścieżka] jako [nazwa]”, aby wskazać inny plik.",None
            if old is None and mode=="replace":return MISSING,None
            if old is None and (len(rows)>=12 or project not in d and len(d)>=8):return "Pamięć nazw modułów pełna. Usuń niepotrzebną nazwę.",None
            content=source(w,path)
            if source(w,path)!=content:return STALE,None
            rows[k]=[name,path,digest(content.decode("utf-8"))];d[project]=rows
            answer=f"Nauczyłem się nazwy modułu {name}: {path}. Możesz prosić „Pokaż plik {name}” lub o konkretne wiersze. Tylko lokalny odczyt, bez zmian kodu."
        if raw!=stored(chat) or project!=chat.project_key():return STALE,None
        persist(chat,raw,d);return answer,None
    except (OSError,ValueError,KeyError,TypeError,UnicodeError,sqlite3.Error,RecursionError):return BAD,None
