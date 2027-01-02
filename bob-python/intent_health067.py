"""Explicit current audit of stored read-only shortcuts; hold unverified exact definitions."""
import json,re,sqlite3,datetime
from natural_chat import fold
from agent import digest
from capture_time053 import now_ms
import intent_corrections066 as lessons

KEY="intent_health067";LIMIT=32768
BAD="Nie potwierdziłem audytu zapamiętanych odczytów. Wybierz folder projektu i sprawdź jego lokalne pliki."
HELD="Zapamiętany odczyt nie został potwierdzony w ostatnim audycie tej definicji. Nie proponuję go. Popraw plik i napisz „Sprawdź wszystkie zapamiętane odczyty projektu” albo zastąp skrót."
STALE="Projekt, poprawki intencji lub wyniki audytu zmieniły się podczas sprawdzania. Poprzedni zapis bez zmian."
def request(text):
    if not isinstance(text,str) or len(text)>200:return None
    t=fold(text).rstrip(" .!?")
    if t in ("sprawdz wszystkie zapamietane odczyty projektu","przeprowadz audyt zapamietanych odczytow projektu"):return "audit"
    if t=="pokaz wyniki audytu odczytow projektu":return "list"
    if t=="usun wyniki audytu odczytow projektu":return "clear"
    return None

def definition(row):
    return digest(json.dumps(row,ensure_ascii=False,separators=(",",":")))
def sha(v):return isinstance(v,str) and bool(lessons.SHA.fullmatch(v))
def key(project,df):return digest(project+"\n"+df)
def load(raw):
    def pairs(v):
        d=dict(v)
        if len(d)!=len(v):raise ValueError(BAD)
        return d
    if type(raw) is not str or len(raw)>LIMIT:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>96:raise ValueError(BAD)
    for k,row in d.items():
        if (type(row) is not list or len(row)!=5 or not sha(row[0]) or not sha(row[1]) or k!=key(*row[:2])
            or row[2] not in ("valid","incomplete","missing","parser")
            or type(row[3]) is not int or not 0<row[3]<4102444800000
            or (not sha(row[4]) if row[2]=="valid" else row[4] is not None)):raise ValueError(BAD)
    return d

def blocked(raw,project,row):
    item=load(raw).get(key(project,definition(row)))
    return item is not None and item[2]!="valid"

def reverified(raw,project,row,evidence,clock=now_ms):
    """Only retire a preexisting negative control of this exact definition.
    Caller has already explicitly replaced it and completed the same read.
    No extra read, new row or transfer of another definition's status.
    """
    if not sha(project) or not sha(evidence):raise ValueError(BAD)
    d=load(raw);df=definition(row);k=key(project,df);old=d.get(k)
    if old is None or old[2]=="valid":return None
    stamp=clock()
    if type(stamp) is not int or not old[3]<=stamp<4102444800000:raise ValueError(STALE)
    when=datetime.datetime.fromtimestamp(old[3]/1000,datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    previous=STATUSES[old[2]]+" ("+when+", zegar urządzenia)"
    d[k]=[project,df,"valid",stamp,evidence]
    updated=json.dumps(d,separators=(",",":"));load(updated)
    return updated,previous

def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(LIMIT+1,KEY)).fetchone()
    return row[0] if row else "{}"
def persist(chat,raw,d):
    updated=json.dumps(d,separators=(",",":"));load(updated)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:raise ValueError(STALE)
STATUSES={"valid":"kompletny odczyt","incomplete":"odczyt niepełny lub niedostępny","missing":"brak dostępnego pliku","parser":"zmienił się parser lub skrót nie jest już obsługiwany"}

def observed(w,row):
    try:
        if not lessons.phrase_ok(row[0]):return "parser",None
        plan,fp,path=lessons.target(row[1])
        if fp!=row[2]:return "parser",None
    except (ValueError,TypeError,KeyError,UnicodeError):return "parser",None
    try:
        if not lessons.existing_path(w,path):return "missing",None
        values=lessons.baseline.observe(w,plan)
        if len(values)==1 and values[0][2] is not None:return "valid",values[0][2]
        return "incomplete",None
    except FileNotFoundError:return "missing",None
    except (OSError,ValueError,TypeError,UnicodeError,ArithmeticError,RecursionError):return "incomplete",None

def report(rows,d,project,mode):
    if not rows:return "Nie mam zapisanych poprawek intencji w tym projekcie."
    states=[];out=["Audyt zapamiętanych odczytów tego projektu:" if mode=="audit" else "Ostatnie zapisane kontrole odczytów tego projektu (audyt lub ponowne potwierdzenie skrótu):"]
    for _,row in sorted(rows.items()):
        status=d.get(key(project,definition(row)))
        if not status:
            out.append("• "+row[0]+": brak zapisanego audytu.");continue
        states.append(status[2]);out.append("• "+row[0]+": "+STATUSES[status[2]]+("." if status[2]=="valid" else "; propozycja wstrzymana."))
    out.append(f"Potwierdzone {states.count('valid')}/{len(rows)}; wstrzymane {sum(s!='valid' for s in states)}; bez audytu {len(rows)-len(states)}.")
    out.append("To wyniki lokalnych odczytów z chwili kontroli, nie trwała gwarancja. Nie zapisuję wartości, nie uruchamiam projektu. Po poprawie plików przeprowadź audyt ponownie; inne skróty bez zmian.")
    return "\n".join(out)

def handle(chat,mode,clock=now_ms):
    try:
        raw=stored(chat);d=load(raw);project=chat.project_key();lr=lessons.stored(chat);rows=lessons.load(lr).get(project,{})
        if mode=="list":return report(rows,d,project,mode)
        if mode=="clear":
            d={k:v for k,v in d.items() if v[0]!=project};answer="Usunąłem wyniki audytu tego projektu. Zapamiętane skróty bez zmian; ich aktualna kompletność niepotwierdzona."
        elif mode=="audit":
            # Never carry a status across a different definition. Prune obsolete project rows.
            d={k:v for k,v in d.items() if v[0]!=project}
            for _,row in sorted(rows.items()):
                state,evidence=observed(chat.s.w,row);stamp=clock();df=definition(row)
                d[key(project,df)]=[project,df,state,stamp,evidence]
            answer=report(rows,d,project,mode)
        else:return BAD
        if project!=chat.project_key() or raw!=stored(chat) or lr!=lessons.stored(chat):return STALE
        persist(chat,raw,d);return answer
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return BAD
