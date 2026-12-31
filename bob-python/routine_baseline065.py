"""Private per-step derived-output baseline for a named read-only routine.
Store only exact routine-version and successful file-tool digest, never values.
"""
import json,re,sqlite3
from agent import digest
from natural_chat import fold
import project_routines065 as routines
import readonly_batch065 as batch

KEY="routine_baselines065"
LIMIT=100000
BAD="Nie potwierdziłem punktu odniesienia rutyny. Użyj zapisanej rutyny z kompletnymi wynikami lokalnych odczytów."
MISSING="Nie ma punktu odniesienia dla tej rutyny w wybranym projekcie. Najpierw zapisz punkt odniesienia rutyny."
STALE="Definicja rutyny zmieniła się. Zapisz jej nowy punkt odniesienia, nie porównuję różnych zestawów."
COMPLETE_FAIL="Nie zapisałem punktu odniesienia: co najmniej jeden lokalny odczyt jest niepełny lub niepotwierdzony. Poprzedni punkt bez zmian."
CAPACITY="Pamięć punktów odniesienia jest pełna (48). Usuń zbędny punkt."
LABELS={"csv":"statystyki CSV","json":"klucze JSON","hash":"SHA-256","glb":"geometria GLB"}
PREFIX="Wyniki planu lokalnych odczytów:\n1. "
SUFFIX="\nKażdy krok ma osobny wynik. Nie uruchamiam kodu ani sieci i nie zmieniam plików."

def request(text):
    if not isinstance(text,str) or len(text)>150:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)(zapisz|zastąp|zastap|usuń|usun) punkt odniesienia rutyny (.{1,40})",t)
    if m:return ("drop" if fold(m[1])=="usun" else "save")," ".join(m[2].split())
    m=re.fullmatch(r"(?iu)porównaj rutynę (.{1,40}) z punktem odniesienia|porownaj rutyne (.{1,40}) z punktem odniesienia",t)
    if m:return "compare"," ".join((m[1] or m[2]).split())
    return None

def load(raw):
    def pairs(v):
        x=dict(v)
        if len(x)!=len(v):raise ValueError(BAD)
        return x
    if type(raw) is not str or len(raw)>LIMIT:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>48:raise ValueError(BAD)
    for k,row in d.items():
        if not routines.SHA.fullmatch(k) or type(row) is not list or len(row)!=2 or not isinstance(row[0],str) or not routines.SHA.fullmatch(row[0]):raise ValueError(BAD)
        steps=row[1]
        if type(steps) is not list or not 1<=len(steps)<=6:raise ValueError(BAD)
        last=0
        for item in steps:
            if (type(item) is not list or len(item)!=3 or type(item[0]) is not int or not last<item[0]<=6
                    or item[1] not in LABELS or type(item[2]) is not str or not routines.SHA.fullmatch(item[2])):raise ValueError(BAD)
            last=item[0]
    return d

def fingerprint(value):return digest(json.dumps(value,ensure_ascii=False,separators=(",",":")))

def valid_result(kind,answer):
    # Only complete, recognizable measurements. A valid duplicate/mismatch
    # count is a measured finding, not labelled improved or regressed.
    if type(answer) is not str or len(answer)>1000 or answer==batch.FAIL:return False
    if kind=="csv":
        m=re.match(r"^Kolumna .+?: liczby ([0-9]+), puste 0, nieliczbowe 0, niezgodna liczba kolumn 0\.\nSuma: ",answer)
        return bool(m and int(m[1])>0)
    if kind=="json":
        return bool(re.match(r"^[^\n]+: Powtórzone klucze w tych samych obiektach JSON: [0-9]+\.",answer))
    if kind=="hash":
        return bool(re.match(r"^SHA-256 \([0-9]+ B\): [a-f0-9]{64}(?:\n|$)",answer))
    if kind=="glb":
        m=re.match(r"^GLB: potwierdzone wymiary prymitywów ([0-9]+), niepotwierdzone 0, rozbieżne lub brak deklaracji min/max [0-9]+\.",answer)
        return bool(m and int(m[1])>0)
    return False

def observe(w,prepared):
    observations=[]
    for i,step in enumerate(prepared,1):
        kind=step[0]
        if kind=="everyday":continue
        output,has_file,_=batch.execute(w,[step])
        result=output[len(PREFIX):-len(SUFFIX)] if has_file and output.startswith(PREFIX) and output.endswith(SUFFIX) else None
        observations.append([i,kind,digest(result) if valid_result(kind,result) else None,result])
    return observations

def prepare(raw,routine_raw,project,mode,name):
    if not routines.valid(name) or not routines.SHA.fullmatch(project):raise ValueError(BAD)
    d=load(raw);k=digest(project+"\n"+routines.key(name));old=d.get(k)
    if mode=="drop":
        if old is None:return MISSING,None,None,None,None
        del d[k];return "Usunąłem punkt odniesienia rutyny. Pliki bez zmian.",json.dumps(d,separators=(",",":")),None,None,None
    row=routines.load(routine_raw).get(project,{}).get(routines.key(name))
    if row is None:return routines.MISSING,None,None,None,None
    version=fingerprint(row)
    if mode=="compare":
        if old is None:return MISSING,None,None,None,None
        if old[0]!=version:return STALE,None,None,None,None
    elif mode!="save":raise ValueError(BAD)
    prepared=routines.checked_plan(row[1])
    if old is None and len(d)>=48:return CAPACITY,None,None,None,None
    return row[0],None,k,version,prepared

def finish(raw,key,version,mode,name,observations):
    d=load(raw)
    if mode=="save":
        if not observations or any(item[2] is None for item in observations):return COMPLETE_FAIL,None
        d[key]=[version,[item[:3] for item in observations]]
        value=json.dumps(d,separators=(",",":"));load(value)
        return ("Zapisałem punkt odniesienia rutyny "+name+": "+str(len(observations))+" kompletnych wyników narzędzi plikowych. Tylko odciski SHA-256, bez starych wartości. Odczyty sekwencyjne, nie atomowy zapis projektu."),value
    old=d.get(key)
    if not old or old[0]!=version or [x[:2] for x in old[1]]!=[x[:2] for x in observations]:
        return STALE,None
    lines=["Porównanie rutyny "+name+" z punktem odniesienia:"]
    for before,(i,kind,current,result) in zip(old[1],observations):
        label=f"Krok {i} ({LABELS[kind]})"
        if current is None:lines.append(label+": niepotwierdzony lub niepełny; nie oceniam różnicy.")
        elif current==before[2]:lines.append(label+": wynik bez zmian.")
        else:lines.append(label+": wynik zmieniony.\nBieżący pomiar: "+result)
    lines.append("Porównuję wyniki wybranych narzędzi, nie wszystkie bajty plików ani jakość projektu. Nie zapisuję poprzednich wartości i nie uznaję zmiany za poprawę. Kroki bez plików pomijam. Punkt odniesienia bez zmian.")
    return "\n".join(lines),None

def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(LIMIT+1,KEY)).fetchone()
    return row[0] if row else "{}"

def handle(chat,command):
    try:
        mode,name=command;project=chat.project_key()
        raw=stored(chat);routine_raw=routines.stored(chat)
        answer,updated,k,version,prepared=prepare(raw,routine_raw,project,mode,name)
        if prepared:
            observed=observe(chat.s.w,prepared)
            answer,updated=finish(raw,k,version,mode,answer,observed)
        if chat.project_key()!=project or raw!=stored(chat) or routine_raw!=routines.stored(chat):return STALE
        if updated is not None:
            with chat.db:
                chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
                count=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount
                if count!=1:return STALE
        return answer
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return BAD
