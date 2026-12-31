"""Explicit project-local mobile GLB budget preference, real read-only audits."""
import json,re,sqlite3
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path,clean_part
import glb_phone_audit062 as audit
KEY="model_budget069"
BAD="Nie potwierdziłem budżetu modeli lub lokalnego odczytu GLB. Podaj jawne liczby i właściwy projekt. Nie zmieniam plików ani pamięci."
MISSING="Nie mam zapamiętanego budżetu modeli dla tego projektu."
STALE="Projekt, budżet lub plik zmieniły się podczas kontroli. Nie potwierdzam wyniku."
PATH=r"[A-Za-z0-9_./-]{1,155}\.glb"
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)(zapami[ęe]taj|zmie[ńn]) bud[żz]et modeli na telefon:\s*([1-9][0-9]{0,3}) MiB i ([1-9][0-9]{0,6}) tr[oó]jk[ąa]t[oó]w",t)
    if m:return ('replace' if fold(m[1])=='zmien' else 'save',int(m[2]),int(m[3]))
    if fold(t)=="pokaz budzet modeli na telefon":return 'show',None,None
    if fold(t)=="usun budzet modeli na telefon":return 'drop',None,None
    m=re.fullmatch(r"(?iu)sprawd[źz] (?:model )?("+PATH+r") wed[łl]ug zapami[ęe]tanego bud[żz]etu",t)
    if m:return 'check',m[1],None
    m=re.fullmatch(r"(?iu)por[oó]wnaj modele ("+PATH+r") i ("+PATH+r") wed[łl]ug zapami[ęe]tanego bud[żz]etu",t)
    if m:return 'compare',m[1],m[2]
    return None
def valid(mem,tri):return type(mem) is int and 1<=mem<=9999 and type(tri) is int and 1<=tri<=9999999
def safe(p):return isinstance(p,str) and bool(re.fullmatch(PATH,p,re.I)) and all(clean_part(part) for part in p.split('/')) and not sensitive(p) and scrub(p)==p
def load(raw):
    def pairs(xs):
        d=dict(xs)
        if len(d)!=len(xs):raise ValueError(BAD)
        return d
    if not isinstance(raw,str) or len(raw)>10000:raise ValueError(BAD)
    data=json.loads(raw,object_pairs_hook=pairs)
    if not isinstance(data,dict) or len(data)>24:raise ValueError(BAD)
    for k,row in data.items():
        if not re.fullmatch(r"[a-f0-9]{64}",k) or not isinstance(row,list) or len(row)!=2 or not valid(*row):raise ValueError(BAD)
    return data
def label(row):return f"Budżet użytkownika w tym projekcie: tekstury {row[0]} MiB (szacowane RGBA8 z mipmapami), trójkąty {row[1]} w instancjach. To Twój limit, nie pomiar FPS ani rzeczywistej pamięci GPU."
def apply(raw,project,cmd):
    mode,a,b=cmd;data=load(raw)
    if not re.fullmatch("[a-f0-9]{64}",project):raise ValueError(BAD)
    prior=data.get(project)
    if mode=='show':return label(prior) if prior else MISSING,None,None
    if mode=='drop':
        if prior is None:return MISSING,None,None
        del data[project];return "Usunąłem budżet modeli tego projektu. Pliki bez zmian.",json.dumps(data,separators=(",",":")),None
    if mode in ('save','replace'):
        if not valid(a,b):raise ValueError(BAD)
        if prior is not None and prior!=[a,b] and mode=='save':return "Inny budżet jest już zapisany. Napisz „Zmień budżet modeli na telefon”, by jawnie go zastąpić.",None,None
        if prior is None and (mode=='replace' or len(data)>=24):return MISSING if mode=='replace' else BAD,None,None
        data[project]=[a,b];updated=json.dumps(data,separators=(",",":"));load(updated)
        return "Zapamiętałem Twój budżet modeli. "+label([a,b]),updated if updated!=raw else None,None
    if mode not in ('check','compare') or not safe(a) or mode=='compare' and (not safe(b) or a==b):raise ValueError(BAD)
    if prior is None:return MISSING,None,None
    return label(prior),None,prior
def stored(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else "{}"
def identity(p):
    s=p.stat();return s.st_size,s.st_mtime_ns,s.st_ino,s.st_dev
def handle(chat,cmd):
    try:
        project=chat.project_key();raw=stored(chat);answer,updated,budget=apply(raw,project,cmd)
        if budget:
            paths=cmd[1:] if cmd[0]=='compare' else (cmd[1],)
            local=[safe_path(chat.s.w.root,p,{'.glb'}) for p in paths]
            before=[identity(p) for p in local]
            reports=[audit.run(chat.s.w,p,*budget) for p in paths]
            if any(identity(p)!=h for p,h in zip(local,before)) or project!=chat.project_key() or raw!=stored(chat):return STALE
            return answer+"\n"+("\n\n".join(reports))+"\n"+("Oba modele sprawdzone osobno pod tym samym limitem. Nie wnioskuję o przewadze wydajności bez pomiarów telefonu." if len(paths)==2 else "Użyłem zapisanych limitów, nie historycznego wyniku.")
        if updated is not None:
            if project!=chat.project_key() or raw!=stored(chat):return STALE
            with chat.db:
                chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
                if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:return STALE
        return answer
    except (OSError,ValueError,TypeError,KeyError,IndexError,ArithmeticError,sqlite3.Error,RecursionError):return BAD
