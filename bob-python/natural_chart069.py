"""Local evidence-selected chart from one current CSV snapshot; no model/network."""
import re,hashlib,base64
from natural_chat import fold
from project_read import scrub
from personal_memory import sensitive
from csv_check053 import parse as parse_csv
from csv_stats054 import NUM
from csv_chart060 import build
from program_adapters import safe_path
KEY="natural_chart069"
HOLD="Nie potwierdziłem jednej bezpiecznej tabeli i rodzaju wykresu. Wskaż nazwę CSV oraz, jeśli trzeba, kolumnę z liczbami i kolumnę grupującą. Nie wysyłam ani nie zmieniam danych."
STALE="Tabela albo wybór zmieniły się od pytania. Nie rysuję na podstawie starej decyzji. Ponów polecenie wykresu."
LEAD=re.compile(r"^(?:(?:a |to |teraz |prosze )?(?:zrob|utworz|przygotuj|pokaz|narysuj|wygeneruj) (?:mi )?wykres(?: sum)?\b|(?:a |to |teraz )?(?:pokaz|przedstaw) (?:mi )?(?:to|te dane|te wyniki|sumy|[a-z0-9_./-]+\.csv) na wykresie\b)")
FILE=re.compile(r"(?iu)^(?:a |to |teraz |proszę |prosze )?(?:(?:zrób|zrob|utwórz|utworz|przygotuj|pokaż|pokaz|narysuj|wygeneruj) (?:mi )?wykres( sum)? (?:z|dla|na podstawie) (?:pliku |tabeli )?([A-Za-z0-9_./-]{1,160}\.csv)|(?:pokaż|pokaz|przedstaw) (?:mi )?([A-Za-z0-9_./-]{1,160}\.csv) na wykresie)$")
CONTEXT=re.compile(r"(?:a |to |teraz |prosze )?(?:(?:zrob|utworz|przygotuj|pokaz|narysuj|wygeneruj) (?:mi )?wykres( sum)?(?: z (?:tej tabeli|tych danych|tych wynikow))?|(?:pokaz|przedstaw) (?:mi )?(?:to|te dane|te wyniki|sumy) na wykresie)")
PRIVATE=re.compile(r"(?:^|[^a-z0-9])(?:id|identyfikator|kod|numer|nip|pesel|regon|pin|telefon|phone|email|mail|adres|address|nazwisko|imie|name|osoba|klient|customer|kontakt|login|user|konto|account|karta|card|haslo|password|token|secret|credential|private|api)(?:$|[^a-z0-9])")
SAFE_HEAD=re.compile(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ .-]{0,59}")
SAFE_CATEGORY=SAFE_HEAD
STRONG_PRIVATE=re.compile(r"hasl|password|token|secret|credential|private.?key|api.?key|pesel|nazwisk|telefon|email|address")
def private_head(h):
    name=fold(re.sub(r"(?<=[a-ząćęłńóśźż])(?=[A-ZĄĆĘŁŃÓŚŹŻ])"," ",h))
    return PRIVATE.search(name) or STRONG_PRIVATE.search(name)
def request(text,a=None):
    import csv_chart060,goal_flow068 as g
    if not isinstance(text,str) or len(text)>800:return None
    if isinstance(a,dict) and a.get("kind")==KEY and a.get("phase")=="choose":
        t=fold(text).strip().rstrip(" .!?")
        c=re.fullmatch(r"(?:wybieram |wybierz |opcja |numer )?([1-8])",t)
        if c:return ("choose",int(c[1]),False)
        if t in ("tak","zgoda","wykonaj","zrob"):return ("choose",1,True)
        if t in ("nie","anuluj","odrzuc"):return ("cancel",None,False)
    raw=" ".join(text.split()).rstrip(" .!?");t=fold(raw)
    if not LEAD.match(t) or csv_chart060.request(text):return None
    m=FILE.fullmatch(raw)
    if m:
        path=m[2] or m[3]
        return ("path",path,bool(m[1])) if g.valid_text(text) and g.lexical_path(path) else ("hold",None,False)
    if CONTEXT.fullmatch(t):
        if isinstance(a,dict) and a.get("kind") in ("project_read",KEY,"goal_selective_recheck069"):return ("context",None,"sum" in t)
        return ("hold",None,False) if t in ("zrob wykres","pokaz wykres","zrob mi wykres","przygotuj wykres") else None
    if ".csv" in t or isinstance(a,dict) and a.get("kind") in ("project_read",KEY,"goal_selective_recheck069") and re.search(r"(?:z tej tabeli|z tych danych|z tych wynikow|(?:to|te dane|te wyniki|sumy) na wykresie|wykres(?: sum)?(?: i | oraz |;|,))",t):return ("hold",None,False)
    return None
def candidates(raw):
    if not isinstance(raw,bytes) or not 1<=len(raw)<=80000:raise ValueError(HOLD)
    text=raw.decode("utf-8","strict")
    if sensitive(text) or scrub(text)!=text:raise ValueError(HOLD)
    tables=[]
    for sep in (",",";","\t"):
        try:rows=parse_csv(text,sep)
        except ValueError:continue
        if rows and len(rows[0])>1:tables.append(rows)
    if len(tables)!=1:raise ValueError(HOLD)
    rows=tables[0];head=[v.strip() for v in rows[0]]
    if not 2<=len(head)<=32 or not 1<=len(rows)-1<=1000 or len({fold(h) for h in head})!=len(head) or any(not h for h in head) or any(len(r)!=len(head) for r in rows[1:]):raise ValueError(HOLD)
    measures=[];groups=[]
    for i,h in enumerate(head):
        if not SAFE_HEAD.fullmatch(h) or private_head(h) or sensitive(h) or scrub(h)!=h:continue
        col=[r[i].strip() for r in rows[1:]]
        if all(NUM.fullmatch(v) for v in col):measures.append(h)
        elif all(SAFE_CATEGORY.fullmatch(v) and not sensitive(v) and scrub(v)==v for v in col) and 1<=len(set(col))<=12:groups.append((h,len(set(col))<len(col)))
    out=[[v,g,repeated] for v in measures for g,repeated in groups]
    if not 1<=len(out)<=8:raise ValueError(HOLD)
    return text,out
def sha(raw):return hashlib.sha256(raw if isinstance(raw,bytes) else raw.encode()).hexdigest()
def source(chat,path):
    import goal_flow068 as g
    if not g.lexical_path(path) or not path.lower().endswith(".csv"):raise ValueError(HOLD)
    f=safe_path(chat.s.w.root,path,{".csv"})
    with f.open("rb") as stream:return stream.read(80001)
def historical_paths(chat,a,content=None):
    import goal_flow068 as g
    import measurement_follow067 as mf
    if not isinstance(a,dict) or a.get("project")!=chat.project_key():return []
    if a.get("kind")=="goal_selective_recheck069":
        from goal_selective_recheck069 import evidence as selected
        result=selected(chat,a)
        if result:return list(dict.fromkeys(s.path for s in result[0][:len(result[1])] if s.kind=="csvstructure"))
    if a.get("goal_flow068") is True:
        evidence=g.saved_evidence(chat,a)
        if evidence:return list(dict.fromkeys(s.path for s in evidence[0][:len(evidence[1])] if s.kind=="csvstructure"))
    if a.get("kind")=="project_read":
        p=mf.validated_marker(chat,a) if content is not None else mf.previous(chat,a)
        if p and p.get("measurement_kinds067")==["csvstructure"]:
            origin=mf.parse_source(mf.source_text(chat,p.get("measurement_source067")))
            last=chat.db.execute("SELECT content FROM chat_messages WHERE role='assistant' ORDER BY id DESC LIMIT 1").fetchone() if content is None else (content,)
            if origin and last and origin[0].lower().endswith(".csv") and ("Podstawowe sprawdzenie pliku "+origin[0]+":") in last[0] and "CSV: separator " in last[0] and "rekordy danych " in last[0]:return [origin[0]]
    return []
def origin_paths(chat,source_sha):
    import json
    rows=chat.db.execute("SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 40").fetchall()
    for i,(role,text,reset,detail) in enumerate(rows):
        if reset:break
        if role=="user" and sha(text)==source_sha and i+1<len(rows):
            r,content,reset,detail=rows[i+1]
            if r!="assistant" or reset or not detail:return []
            try:return historical_paths(chat,json.loads(detail),content)
            except (ValueError,TypeError):return []
    return []
def route(chat,text,a):
    req=request(text,a)
    if req is None:return None
    mode,path,sums=req;project=chat.project_key()
    import goal_flow068 as g,measurement_follow067 as mf
    paths=historical_paths(chat,a) if mode=="context" else []
    chat.add("user",text if g.valid_text(text) else "[Pominięto prywatny zakres wykresu]")
    if mode=="cancel":return chat.result("Anulowałem przygotowanie wykresu. Plik bez zmian.")
    if mode=="hold":return chat.result(HOLD)
    if mode=="context":
        if len(paths)!=1:return chat.result(HOLD+(" W poprzednim odczycie: "+", ".join(paths)+"." if paths else ""))
        path=paths[0]
    try:
        if mode=="choose":
            if a.get("project")!=project or a.get("phase")!="choose" or set(a)!={"kind","project","phase","path","sha","choices","source","sum"}:raise ValueError(STALE)
            original=mf.source_text(chat,a["source"]);original_req=request(original,{"kind":"project_read"})
            if not original_req or original_req[0] not in ("path","context") or original_req[0]=="path" and original_req[1]!=a["path"] or original_req[2]!=a["sum"] or original_req[0]=="context" and origin_paths(chat,a["source"])!=[a["path"]]:raise ValueError(STALE)
            number=path;path=a["path"];raw=source(chat,path);data,options=candidates(raw)
            if sha(raw)!=a["sha"] or options!=a["choices"] or not 1<=number<=len(options):raise ValueError(STALE)
            if sums and len(options)!=1:return chat.result("Wybierz numer jednego z "+str(len(options))+" wykresów. Nie wybrałem za Ciebie.",anchor=a)
            choice=options[number-1];source_sha=a["source"]
        else:
            raw=source(chat,path);data,options=candidates(raw);source_sha=sha(text)
            if len(options)!=1 or options[0][2] and not sums:
                marker={"kind":KEY,"project":project,"phase":"choose","path":path,"sha":sha(raw),"choices":options,"source":source_sha,"sum":sums}
                return chat.result("Z aktualnego pliku "+path+" mogę bez zgadywania utworzyć następujące wykresy. Wybierz numer: "+"; ".join(f"{i}. Suma {x[0]} według {x[1]}" for i,x in enumerate(options,1))+". Każdy słupek oznacza sumę liczbową w grupie. Nie generowałem jeszcze wykresu.",anchor=marker)
            choice=options[0]
        if chat.project_key()!=project:raise ValueError(STALE)
        png,report=build(data,choice[0],choice[1])
        marker={"kind":KEY,"project":project,"phase":"done","path":path,"sha":sha(raw),"value":choice[0],"group":choice[1]}
        return chat.result(f"Utworzyłem lokalny wykres z odczytanej kopii {path}: suma {choice[0]} według {choice[1]}.\n"+report+f"\nSHA-256 odczytanej tabeli: {sha(raw)}. Oryginał bez zmian; niczego nie wysłałem.",anchor=marker,photo_image=base64.b64encode(png).decode())
    except (ValueError,TypeError,KeyError,OSError,UnicodeError,ArithmeticError,RecursionError):return chat.result(STALE if mode=="choose" else HOLD)
