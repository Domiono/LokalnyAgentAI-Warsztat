"""Portable, bounded verified read-only intent lessons. Explicit local file IO only."""
import json,re,sqlite3
from pathlib import Path
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path,clean_part
from json_format052 import validate as strict_json
import intent_corrections066 as lessons

FORMAT="bob-verified-read-lessons-1";CAP=16384
BAD="Nie przeniosłem odczytów projektu. Wymagam kompletnego pakietu zweryfikowanych lokalnych odczytów CSV/JSON/GLB/SHA-256 (bez oczekiwanych sum), bez konfliktów, danych dostępowych i niepełnych wyników. Pamięć bez zmian."
STALE="Projekt, plik pakietu lub zapamiętane odczyty zmieniły się podczas sprawdzania. Nie potwierdziłem operacji."
EXISTS="Nie nadpisałem istniejącego pliku pakietu. Wskaż nową nazwę JSON."
def request(text):
    if not isinstance(text,str) or len(text)>350:return None
    t=text.strip()
    m=re.fullmatch(r"(?iu)wyeksportuj odczyty projektu do pliku\s+(.+)",t)
    if m:return "export",m[1].strip()
    m=re.fullmatch(r"(?iu)zaimportuj odczyty projektu z pliku\s+(.+)",t)
    if m:return "import",m[1].strip()
    if fold(t).startswith(("wyeksportuj odczyty projektu","zaimportuj odczyty projektu")):return "bad",None
    return None

def valid_name(name):
    return (isinstance(name,str) and bool(re.fullmatch(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\.json",name,re.I))
        and clean_part(name) and not sensitive(name) and scrub(name)==name)

def checked(phrase,command):
    if not lessons.phrase_ok(phrase) or phrase!=lessons.clean_phrase(phrase) or "@" in phrase or "@" in command:
        raise ValueError(BAD)
    plan,fingerprint,path=lessons.target(command)
    if plan[0][0]=="hash" and plan[0][1][1] is not None:raise ValueError(BAD)
    return plan,fingerprint,path

def verify(w,plan,path):
    if not lessons.existing_path(w,path):raise ValueError(BAD)
    observed=lessons.baseline.observe(w,plan)
    if len(observed)!=1 or observed[0][2] is None:raise ValueError(BAD)

def package(rows):
    if not 1<=len(rows)<=12:raise ValueError(BAD)
    data=json.dumps({"format":FORMAT,"lessons":rows},ensure_ascii=False,separators=(",",":")).encode("utf-8")
    decode(data)
    return data

def decode(data):
    if type(data) is not bytes or not 1<=len(data)<=CAP:raise ValueError(BAD)
    text=data.decode("utf-8-sig");strict_json(text)
    obj=json.loads(text)
    if type(obj) is not dict or set(obj)!={"format","lessons"} or obj["format"]!=FORMAT:raise ValueError(BAD)
    rows=obj["lessons"]
    if type(rows) is not list or not 1<=len(rows)<=12:raise ValueError(BAD)
    keys=set()
    for row in rows:
        if type(row) is not list or len(row)!=2 or any(type(v) is not str for v in row):raise ValueError(BAD)
        phrase,command=row
        checked(phrase,command);k=lessons.key(phrase)
        if k in keys:raise ValueError(BAD)
        keys.add(k)
    return rows

def export_data(raw,project,w):
    if not lessons.SHA.fullmatch(project):raise ValueError(BAD)
    rows=lessons.load(raw).get(project,{})
    portable=[]
    for _,(phrase,command,old_fp) in sorted(rows.items()):
        plan,fp,path=checked(phrase,command)
        if fp!=old_fp:raise ValueError(BAD)
        verify(w,plan,path)
        portable.append([phrase,command])
    return package(portable)

def import_data(raw,project,data,w):
    if not lessons.SHA.fullmatch(project):raise ValueError(BAD)
    d=lessons.load(raw);old=d.get(project,{})
    if project not in d and len(d)>=8:raise ValueError(BAD)
    rows=decode(data);new=dict(old);added=0
    # All rows parsed and conflicts preflighted before reads or mutation.
    prepared=[]
    for phrase,command in rows:
        k=lessons.key(phrase);plan,fp,path=checked(phrase,command);entry=[phrase,command,fp]
        if k in new and new[k]!=entry:raise ValueError(BAD)
        if k not in new:new[k]=entry;added+=1
        prepared.append((plan,path))
    if len(new)>12:raise ValueError(BAD)
    for plan,path in prepared:verify(w,plan,path)
    d[project]=new
    encoded=json.dumps(d,ensure_ascii=False,separators=(",",":"));lessons.load(encoded)
    return d,added,len(rows)-added

def read(w,name):
    path=safe_path(w.root,name,{".json"})
    with path.open("rb") as stream:return stream.read(CAP+1)

def handle(chat,command,provider=None):
    mode,name=command
    bad=provider.BAD if provider else BAD
    active=provider or lessons
    if mode=="bad" or not valid_name(name):return bad
    project=chat.project_key();raw=active.stored(chat);w=chat.s.w
    try:
        if mode=="export":
            path=safe_path(w.root,name,{".json"},must_exist=False)
            # Do not export into an existing local file, even if content matches.
            for i,existing in enumerate(w.root.iterdir()):
                if i>=2000:return bad
                if existing.name.casefold()==name.casefold():return EXISTS
            if path.exists():return EXISTS
            data=(provider.export_data if provider else export_data)(raw,project,w)
            if chat.project_key()!=project or active.stored(chat)!=raw:return STALE
            with path.open("xb") as stream:stream.write(data);stream.flush()
            if read(w,name)!=data or chat.project_key()!=project or active.stored(chat)!=raw:return STALE
            if provider:return provider.exported(name)
            return ("Wyeksportowałem sprawdzone odczyty do lokalnego pliku "+name+". Możesz przenieść go razem z plikami projektu na drugi komputer. "
                    "Pakiet zawiera wyłącznie nazwy skrótów i polecenia z względnymi ścieżkami (mogą ujawniać nazwy plików i kolumn), bez wyników, historii czy danych dostępowych. Nie wysłałem go do sieci.")
        data=read(w,name);d,added,unchanged=(provider.import_data if provider else import_data)(raw,project,data,w)
        if chat.project_key()!=project or active.stored(chat)!=raw or read(w,name)!=data:return STALE
        if added:active.persist(chat,raw,d)
        if provider:return provider.imported(added,unchanged)
        return ("Zaimportowałem sprawdzone odczyty do bieżącego projektu: "+str(added)+" nowych, "+str(unchanged)+" już identycznych. "
                "Ponownie potwierdziłem kompletne lokalne odczyty w tym folderze. Nie przenoszę wyników ani nie uruchamiam zapisanych poleceń automatycznie. Pliki bez zmian.")
    except FileExistsError:return EXISTS
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return bad
