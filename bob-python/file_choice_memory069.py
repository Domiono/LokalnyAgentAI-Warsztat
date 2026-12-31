"""Remember an explicitly selected duplicate filename only under the exact inventory."""
import json,re,sqlite3
from natural_chat import fold
from agent import digest
from personal_memory import sensitive
from project_read import scrub
from program_adapters import clean_part
import file_locator056 as locator
import capture_time053
KEY="file_choice_memory069";TTL=30*86400000
BAD="Nie potwierdziłem zapamiętanego wyboru. Najpierw wyszukaj dokładną nazwę i wybierz właściwy plik z pełnej listy. Nie odczytałem treści."
STALE="Lista nazw lub projekt się zmieniły. Nie stosuję poprzedniego wyboru; wyszukaj nazwę ponownie."
def request(text):
    if not isinstance(text,str) or len(text)>260:return None
    t=text.strip().rstrip(".!?")
    n=fold(t)
    if n=="zapamietaj ten wybor pliku":return 'save',None
    if n=="zmien zapamietany wybor pliku":return 'replace',None
    if n=="wybierz zapamietany plik":return 'choose',None
    m=re.fullmatch(r"(?iu)usu[ńn] zapami[ęe]tany wyb[oó]r pliku (.+)",t)
    return ('drop',m[1]) if m else None
def valid(name,choices):
    return isinstance(name,str) and locator.request("Znajdź plik "+name)==name and not sensitive(name) and isinstance(choices,list) and 2<=len(choices)<=10 and choices==sorted(set(choices)) and all(isinstance(p,str) and re.fullmatch(r"[A-Za-z0-9_./ -]{1,160}",p) and all(clean_part(part) for part in p.split('/')) and not sensitive(p) and scrub(p)==p and p.rsplit('/',1)[-1].lower()==name.lower() for p in choices)
def key(project,name):return digest(project+"\n"+name.lower())
def finger(choices):return digest(json.dumps(choices,separators=(",",":"),ensure_ascii=False))
def load(raw):
    def pairs(xs):
        d=dict(xs)
        if len(d)!=len(xs):raise ValueError(BAD)
        return d
    if not isinstance(raw,str) or len(raw)>10000:raise ValueError(BAD)
    data=json.loads(raw,object_pairs_hook=pairs)
    if not isinstance(data,dict) or len(data)>40:raise ValueError(BAD)
    for k,r in data.items():
        if not re.fullmatch(r"[a-f0-9]{64}",k) or not isinstance(r,list) or len(r)!=3 or not isinstance(r[0],str) or not re.fullmatch(r"[a-f0-9]{64}",r[0]) or type(r[1]) is not int or not 1<=r[1]<=10 or type(r[2]) is not int or not 0<r[2]<4102444800000:raise ValueError(BAD)
    return data
def stored(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else "{}"
def persist(chat,raw,new):
    value=json.dumps(new,separators=(",",":"));load(value)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,KEY,raw)).rowcount!=1:raise ValueError(STALE)
def active(r,now):return 0<=now-r[2]<TTL
def chosen(raw,project,name,choices,now):
    if not valid(name,choices):return None
    r=load(raw).get(key(project,name))
    if r and r[0]==finger(choices) and active(r,now) and 1<=r[1]<=len(choices):return r[1]
    return None
def suggest(chat,name,choices):
    try:
        index=chosen(stored(chat),chat.project_key(),name,choices,capture_time053.now_ms())
        if index:return f"\nZapamiętany wybór dla tej samej listy: nr {index}, {choices[index-1]}. Napisz „Wybierz zapamiętany plik” albo wybierz inny numer."
    except (ValueError,TypeError,KeyError,sqlite3.Error):pass
    return ""
def handle(chat,a,cmd):
    mode,arg=cmd
    try:
        project=chat.project_key();raw=stored(chat);data=load(raw);now=capture_time053.now_ms()
        if mode=='drop':
            if not isinstance(arg,str) or locator.request("Znajdź plik "+arg)!=arg or sensitive(arg):return chat.result(BAD)
            data.pop(key(project,arg),None);persist(chat,raw,data)
            return chat.result("Usunąłem zapamiętany wybór pliku dla tej nazwy. Pliki bez zmian.")
        if not isinstance(a,dict) or a.get('kind')!='project_read' or a.get('project')!=project:return chat.result(BAD)
        name=a.get('locator_name067');choices=a.get('locator_candidates067')
        if not valid(name,choices):return chat.result(BAD)
        actual=[];locator.run(chat.s.w,name,actual)
        if actual!=choices:return chat.result(STALE)
        if mode=='choose':
            index=chosen(raw,project,name,choices,now)
            if not index or raw!=stored(chat) or project!=chat.project_key():return chat.result(STALE)
            import file_selection067
            return file_selection067.handle(chat,a,index)
        path=a.get('located_path')
        if mode not in ('save','replace') or a.get('choice_verified069')!=finger(choices) or path not in choices:return chat.result(BAD)
        index=choices.index(path)+1;k=key(project,name)
        prior=data.get(k);data={i:r for i,r in data.items() if active(r,now)}
        if prior and active(prior,now) and prior[:2]!=[finger(choices),index] and mode=='save':return chat.result("Istnieje inny zapamiętany wybór tej nazwy. Napisz „Zmień zapamiętany wybór pliku” po wskazaniu właściwego pliku.",anchor=a)
        if k not in data and len(data)>=40:return chat.result(BAD)
        data[k]=[finger(choices),index,now]
        if project!=chat.project_key() or raw!=stored(chat):return chat.result(STALE)
        persist(chat,raw,data)
        return chat.result("Zapamiętałem ten wybór na 30 dni dla dokładnie tej nazwy, projektu i listy plików. Zachowuję tylko odciski listy i numer, nie ścieżki ani treści. Kolejny wybór wymaga Twojej decyzji.",anchor=a)
    except (ValueError,OSError,TypeError,KeyError,sqlite3.Error,RecursionError):return chat.result(BAD)
