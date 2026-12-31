"""Portable named multi-read routines, not their measured results or histories."""
import re,json,sqlite3
from natural_chat import fold
from json_format052 import validate as strict_json
import project_routines065 as routines, routine_baseline065 as baseline
import portable_lessons066 as package

FORMAT="bob-verified-routines-1"
BAD="Nie przeniosłem rutyn. Pakiet musi zawierać 2–6 bezpiecznych lokalnych odczytów w każdej rutynie, z kompletnymi wynikami w tym projekcie, bez kolizji nazw i oczekiwanych sum. Pamięć bez zmian."
STALE=package.STALE
stored=routines.stored

def request(text):
    if not isinstance(text,str) or len(text)>350:return None
    t=text.strip()
    m=re.fullmatch(r"(?iu)wyeksportuj rutyny projektu do pliku\s+(.+)",t)
    if m:return "export",m[1].strip()
    m=re.fullmatch(r"(?iu)zaimportuj rutyny projektu z pliku\s+(.+)",t)
    if m:return "import",m[1].strip()
    if fold(t).startswith(("wyeksportuj rutyny projektu","zaimportuj rutyny projektu")):return "bad",None
    return None

def checked(name,rows):
    if not routines.valid(name):raise ValueError(BAD)
    prepared=routines.checked_plan(rows)
    if any(k=="everyday" or k=="hash" and args[1] is not None for k,args,_ in prepared):raise ValueError(BAD)
    return prepared

def decode(data):
    if type(data) is not bytes or not 1<=len(data)<=package.CAP:raise ValueError(BAD)
    text=data.decode("utf-8-sig");strict_json(text);obj=json.loads(text)
    if type(obj) is not dict or set(obj)!={"format","routines"} or obj["format"]!=FORMAT:raise ValueError(BAD)
    rows=obj["routines"]
    if type(rows) is not list or not 1<=len(rows)<=6:raise ValueError(BAD)
    names=set()
    for entry in rows:
        if type(entry) is not list or len(entry)!=2:raise ValueError(BAD)
        label,steps=entry;checked(label,steps)
        k=routines.key(label)
        if k in names:raise ValueError(BAD)
        names.add(k)
    return rows

def verify(w,prepared):
    observations=baseline.observe(w,prepared)
    if len(observations)!=len(prepared) or any(row[2] is None for row in observations):raise ValueError(BAD)

def export_data(raw,project,w):
    if not routines.SHA.fullmatch(project):raise ValueError(BAD)
    rows=routines.load(raw).get(project,{})
    portable=[];plans=[]
    for _,(name,steps,_) in sorted(rows.items()):
        plans.append(checked(name,steps));portable.append([name,steps])
    data=json.dumps({"format":FORMAT,"routines":portable},ensure_ascii=False,separators=(",",":")).encode()
    decode(data)
    for plan in plans:verify(w,plan)
    return data

def import_data(raw,project,data,w):
    if not routines.SHA.fullmatch(project):raise ValueError(BAD)
    d=routines.load(raw);old=d.get(project,{})
    if project not in d and len(d)>=8:raise ValueError(BAD)
    rows=decode(data);new=dict(old);added=0;plans=[]
    for name,steps in rows:
        p=checked(name,steps);k=routines.key(name);entry=[name,steps,[x[0] for x in p]]
        if k in new and new[k]!=entry:raise ValueError(BAD)
        if k not in new:new[k]=entry;added+=1
        plans.append(p)
    if len(new)>6:raise ValueError(BAD)
    for p in plans:verify(w,p)
    d[project]=new;routines.load(json.dumps(d,ensure_ascii=False,separators=(",",":")))
    return d,added,len(rows)-added

def persist(chat,raw,new):
    value=json.dumps(new,ensure_ascii=False,separators=(",",":"));routines.load(value)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(routines.KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,routines.KEY,raw)).rowcount!=1:raise ValueError(STALE)

def exported(name):
    return "Wyeksportowałem sprawdzone rutyny do lokalnego pliku "+name+". Możesz przenieść go razem z projektem na telefon lub komputer. Pakiet zawiera nazwy rutyn i kroki z względnymi ścieżkami (mogą ujawniać nazwy plików i kolumn), bez wyników, historii, punktów odniesienia czy danych dostępowych. Nie wysłałem go do sieci."
def imported(added,unchanged):
    return f"Zaimportowałem sprawdzone rutyny: {added} nowych, {unchanged} już identycznych. Każdy krok potwierdziłem na lokalnych danych tego projektu; stare wyniki ani punkty odniesienia nie zostały przeniesione. Uruchom rutynę po nazwie. Pliki bez zmian."
