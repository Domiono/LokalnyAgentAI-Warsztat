"""Explicit project import-name restrictions and read-only audit of current/staged Python."""
import ast,json,re,sqlite3
from collections import Counter
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from project_audit052 import read_bytes
from function_probe059 import safe,fresh
from python_lexical063 import scan
from diagnosis_evidence065 import masked
KEY="import_policy069";BAD="Nie potwierdziłem ograniczenia lub odczytu Python w wybranym projekcie. Nie zmieniam kodu ani pamięci."
MISSING="Nie mam zapamiętanych zakazów importu dla tego projektu."
STALE="Projekt, plik, propozycja lub pamięć ograniczeń zmieniły się podczas kontroli."
ID=r"[A-Za-z_][A-Za-z0-9_]{0,59}"
MOD=ID+r"(?:\."+ID+r")*"
PART=MOD+r"(?:\s+as\s+"+ID+r")?"
FROMPART=r"(?:\*|"+ID+r"(?:\s+as\s+"+ID+r")?)"
IMPORT=re.compile(r"\s*import\s+("+PART+r"(?:\s*,\s*"+PART+r")*)\s*")
FROM=re.compile(r"\s*from\s+("+MOD+r")\s+import\s+"+FROMPART+r"(?:\s*,\s*"+FROMPART+r")*\s*")
TOKEN=re.compile(r"\b(?:import|from|__import__|import_module|exec|eval)\b")
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)(zapami[ęe]taj zakaz importu|usu[ńn] zakaz importu) ("+ID+r") w tym projekcie",t)
    if m:return ('save' if fold(m[1]).startswith('zapamietaj') else 'drop',m[2])
    if fold(t)=="pokaz zakazy importu w tym projekcie":return 'show',None
    if fold(t)=="sprawdz poprawke wedlug zapamietanych zakazow importu":return 'draft',None
    m=re.fullmatch(r"(?iu)sprawd[źz] plik ([A-Za-z0-9_./-]{1,155}\.py) wed[łl]ug zapami[ęe]tanych zakaz[oó]w importu",t)
    return ('check',m[1]) if m else None
def valid(module):
    return isinstance(module,str) and bool(re.fullmatch(ID,module)) and not sensitive(module) and scrub(module)==module and not re.search(r"secret|credential|password|token|private_key",module,re.I)
def load(raw):
    def pairs(xs):
        d=dict(xs)
        if len(d)!=len(xs):raise ValueError(BAD)
        return d
    if not isinstance(raw,str) or len(raw)>60000:raise ValueError(BAD)
    data=json.loads(raw,object_pairs_hook=pairs)
    if not isinstance(data,dict) or len(data)>24:raise ValueError(BAD)
    for k,row in data.items():
        if not re.fullmatch(r"[a-f0-9]{64}",k) or not isinstance(row,list) or not 1<=len(row)<=16 or not all(valid(m) for m in row) or row!=sorted(set(row)):raise ValueError(BAD)
    return data
def inspect(source,rules):
    if scrub(source)!=source or scan(source)[0]!='ok':raise ValueError(BAD)
    ast.parse(source)
    counts=Counter();evidence=[];unknown=0
    for i,line in enumerate(masked(source,'.py'),1):
        m=IMPORT.fullmatch(line);n=FROM.fullmatch(line)
        if m:modules=[v.strip().split()[0].split('.')[0] for v in m[1].split(',')]
        elif n:modules=[n[1].split('.')[0]]
        else:
            if TOKEN.search(line):unknown+=1
            continue
        for mod in modules:
            if mod in rules:
                counts[mod]+=1
                if len(evidence)<16:evidence.append(f"• wiersz {i}: {mod}")
    return counts,unknown,evidence
def report(path,rules,old,new=None):
    before,unknown,evidence=inspect(old,rules)
    if new is None:
        text=f"Zakazy importu w {path}: {sum(before.values())} jawnych naruszeń; niepotwierdzone konstrukcje {unknown}."
    else:
        after,n,evidence=inspect(new,rules);gains=sum(max(0,after[k]-before[k]) for k in rules)
        text=f"Zakazy importu w poprawce {path}: przed {sum(before.values())}, po {sum(after.values())}; nowe jawne naruszenia {gains}. Niepotwierdzone konstrukcje: przed {unknown}, po {n}."
        if gains:text+=" Nie zalecam zapisu tej poprawki przed zmianą wyboru bibliotek."
    return text+("\n"+"\n".join(evidence) if evidence else "")+"\nTo kontrola jawnych bezwzględnych nazw importu, nie pełne wykrywanie zależności dynamicznych ani instalacji bibliotek. Nie uruchomiłem kodu, nie zmieniłem pliku ani propozycji."
def stored(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else "{}"
def handle(chat,cmd):
    mode,arg=cmd;w=chat.s.w
    try:
        project=chat.project_key();raw=stored(chat);data=load(raw);rules=data.get(project,[])
        if mode=='show':return "Zapamiętane zakazy importu: "+", ".join(rules)+"." if rules else MISSING
        if mode in ('save','drop'):
            if not valid(arg):return BAD
            if mode=='save':
                if arg not in rules and (len(rules)>=16 or project not in data and len(data)>=24):return BAD
                data[project]=sorted(set(rules+[arg]));answer="Zapamiętałem zakaz importu "+arg+" w tym projekcie. Będę go sprawdzał na Twoje polecenie; sam nie zmieniam kodu."
            else:
                if arg not in rules:return MISSING
                rules.remove(arg)
                if not rules:data.pop(project,None)
                answer="Usunąłem zakaz importu "+arg+". Kod bez zmian."
            updated=json.dumps(data,separators=(",",":"));load(updated)
            if project!=chat.project_key() or raw!=stored(chat):return STALE
            with chat.db:
                chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
                if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:return STALE
            return answer
        if not rules:return MISSING
        draft=None;new=None
        if mode=='draft':
            if len(w.pending)!=1 or w.groups:return BAD
            key,draft=next(iter(w.pending.items()));path=draft['path']
            if not safe(path) or not path.lower().endswith('.py') or not fresh(w,draft):return BAD
            new=draft['text']
        else:path=arg
        if not safe(path) or not path.lower().endswith('.py'):return BAD
        old=read_bytes(w,path).decode('utf-8');answer=report(path,rules,old,new)
        if project!=chat.project_key() or raw!=stored(chat) or old!=read_bytes(w,path).decode('utf-8') or draft is not None and (len(w.pending)!=1 or w.groups or w.pending.get(key) is not draft or new!=draft['text'] or not fresh(w,draft)):return STALE
        return answer
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,SyntaxError,RecursionError):return BAD
