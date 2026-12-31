"""User-owned JSON type/absence requirements, local and value-free."""
import json,re,sqlite3
from natural_chat import fold
from agent import digest
from personal_memory import sensitive
from project_read import scrub
from project_vocabulary065 import path_ok
from project_audit052 import read_bytes
from json_format052 import validate
from json_schema056 import kind
KEY="json_requirements069"
TYPES={'liczba':'number','tekst':'string','logiczna':'boolean','obiekt':'object','tablica':'array','null':'null','brak':'absent'}
LABEL={v:k for k,v in TYPES.items()}
BAD="Nie potwierdziłem wymagania JSON. Wskaż jawny plik projektu, zwykłą nazwę pola i typ. Wymagam poprawnego obiektu JSON bez duplikatów. Nie zmieniam pliku ani pamięci."
MISSING="Nie mam zapamiętanego wymagania dla tego pliku i projektu."
STALE="Plik, projekt lub pamięć wymagań zmieniły się podczas kontroli. Niczego nie zapisałem."
PATH=r"[A-Za-z0-9_./-]{1,155}\.json"
FIELD=r"[A-Za-z][A-Za-z0-9_-]{0,39}"
def safe_path(p):return isinstance(p,str) and bool(re.fullmatch(PATH,p,re.I)) and path_ok(p)
def field_ok(k):return isinstance(k,str) and bool(re.fullmatch(FIELD,k)) and not sensitive(k) and scrub(k)==k and not re.search("secret|credential|password|token|private.?key|api.?key|haslo",k,re.I)
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)(zapami[ęe]taj|zmie[ńn]) wymaganie JSON w ("+PATH+r"):\s*pole ("+FIELD+r") ma by[ćc] ("+"|".join(TYPES)+")",t)
    if m:return ('replace' if fold(m[1])=='zmien' else 'save',m[2],m[3],TYPES[fold(m[4])])
    m=re.fullmatch(r"(?iu)usu[ńn] wymaganie JSON w ("+PATH+r"):\s*pole ("+FIELD+r")",t)
    if m:return 'drop',m[1],m[2],None
    m=re.fullmatch(r"(?iu)sprawd[źz] zapami[ęe]tane wymagania JSON w ("+PATH+r")",t)
    if m:return 'check',m[1],None,None
    m=re.fullmatch(r"(?iu)sprawd[źz] JSON ("+PATH+r") wed[łl]ug zapami[ęe]tanych wymaga[ńn] z ("+PATH+r")",t)
    if m:return 'compare',m[2],m[1],None
    if re.match(r'^(?:zapamietaj|zmien|usun) wymaganie json|^sprawdz zapamietane wymagania json',fold(t)):return 'bad',None,None,None
    return None
def load(raw):
    def pairs(xs):
        d=dict(xs)
        if len(d)!=len(xs):raise ValueError(BAD)
        return d
    if not isinstance(raw,str) or len(raw)>60000:raise ValueError(BAD)
    data=json.loads(raw,object_pairs_hook=pairs)
    if not isinstance(data,dict) or len(data)>24:raise ValueError(BAD)
    for k,r in data.items():
        if not re.fullmatch(r"[a-f0-9]{64}",k) or not isinstance(r,dict) or not 1<=len(r)<=12 or any(not field_ok(p) or t not in LABEL for p,t in r.items()):raise ValueError(BAD)
    return data
def shape(source):
    if scrub(source)!=source:raise ValueError(BAD)
    validate(source);doc=json.loads(source)
    if not isinstance(doc,dict) or len(doc)>1000:raise ValueError(BAD)
    return {k:kind(v) for k,v in doc.items()}
def report(rules,actual):
    good=0;rows=[]
    for field,t in sorted(rules.items()):
        got=actual.get(field,'absent');ok=t==got;good+=ok
        rows.append(f"• {field}: oczekiwano {LABEL[t]}, odczytano {LABEL[got]} — {'OK' if ok else 'NIEZGODNE'}")
    return f"Kontrola wymagań JSON: {good}/{len(rules)} zgodnych.\n"+"\n".join(rows)+"\nNie pokazuję wartości i nie zmieniam pliku.",good
def apply(raw,project,cmd,source=None,target=None):
    mode,path,field,t=cmd
    if not safe_path(path) or not re.fullmatch("[a-f0-9]{64}",project):raise ValueError(BAD)
    key=digest(project+"\n"+path);data=load(raw);rules=data.get(key,{})
    if mode=='drop':
        if not field_ok(field) or field not in rules:return MISSING,None
        del rules[field]
        if not rules:data.pop(key)
        return "Usunąłem wymaganie JSON dla pola "+field+". Plik bez zmian.",json.dumps(data,separators=(",",":"))
    if mode=='compare':
        if not rules:return MISSING,None
        if not safe_path(field) or field==path:raise ValueError(BAD)
        _,passed=report(rules,shape(source))
        if passed!=len(rules):return "Wymagania źródłowe nie są aktualnie spełnione. Nie zastosowałem ich do drugiego pliku.",None
        answer,_=report(rules,shape(target))
        return "Źródło spełnia wszystkie zapamiętane wymagania. Drugi plik: "+answer+"\nNie zapisałem wymagań dla drugiego pliku.",None
    actual=shape(source)
    if mode=='check':
        if not rules:return MISSING,None
        return report(rules,actual)[0],None
    if mode not in ('save','replace') or not field_ok(field) or t not in LABEL:raise ValueError(BAD)
    if mode=='save' and field in rules and rules[field]!=t:return "To pole ma już inne wymaganie. Napisz „Zmień wymaganie JSON”, aby je jawnie zastąpić.",None
    if mode=='replace' and field not in rules:return MISSING,None
    if field not in rules and (len(rules)>=12 or key not in data and len(data)>=24):raise ValueError(BAD)
    rules[field]=t;data[key]=rules
    updated=json.dumps(data,separators=(",",":"));load(updated)
    answer,_=report(rules,actual)
    return "Zapamiętałem Twoje wymaganie JSON (typ albo brak pola, nie jego wartość). "+answer,updated if updated!=raw else None
def stored(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else "{}"
def handle(chat,cmd):
    mode,path,field,_=cmd;w=chat.s.w
    try:
        if not safe_path(path) or mode=='compare' and not safe_path(field):return BAD
        project=chat.project_key();raw=stored(chat)
        source=read_bytes(w,path).decode('utf-8') if mode!='drop' else None
        target=read_bytes(w,field).decode('utf-8') if mode=='compare' else None
        answer,updated=apply(raw,project,cmd,source,target)
        if project!=chat.project_key() or raw!=stored(chat) or source is not None and source!=read_bytes(w,path).decode('utf-8') or target is not None and target!=read_bytes(w,field).decode('utf-8'):return STALE
        if updated is not None:
            with chat.db:
                chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
                if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:return STALE
        return answer
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return BAD
