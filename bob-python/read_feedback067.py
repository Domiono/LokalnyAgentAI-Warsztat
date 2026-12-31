"""Explicit accepted/rejected read recommendations, context-scoped and expiring."""
import json,re,sqlite3
from natural_chat import fold
from agent import digest
from capture_time053 import now_ms
import intent_corrections066 as lessons

KEY="read_feedback067";LIMIT=32768;TTL=30*86400000;ORDERED="ordered068"
BAD="Nie zapisałem wyboru. Wybierz podobny zapamiętany odczyt i, przy potwierdzaniu trafności, wykonaj dokładnie zalecane lokalne polecenie z kompletnym wynikiem."
STALE="Wybór albo jego dowód jest już nieaktualny. Wybierz odczyt ponownie."
def request(text):
    if not isinstance(text,str) or len(text)>160:return None
    t=fold(text).rstrip(" .!?")
    if t in ("ten zapamietany odczyt byl trafny","potwierdz trafnosc zapamietanego odczytu"):return "accept"
    if t in ("odrzuc te zapamietana propozycje","ta zapamietana propozycja jest nietrafna"):return "reject"
    if t=="usun wybory zapamietanych odczytow":return "clear"
    if t=="pokaz wybory zapamietanych odczytow":return "list"
    return None

def definition(row):
    return digest(json.dumps(row,ensure_ascii=False,separators=(",",":")))

def context(query):
    """Identity preserves order, negation, stopwords and Polish diacritics."""
    if not isinstance(query,str) or not lessons.phrase_shape(query):return None
    return digest(ORDERED+"\n"+lessons.clean_phrase(query).lower())

def ordered(row):return len(row)==7 and row[6]==ORDERED

def rowkey(project,ctx,df):return digest(project+"\n"+ctx+"\n"+df)
def sha(v):return isinstance(v,str) and bool(lessons.SHA.fullmatch(v))
def load(raw):
    def pairs(v):
        d=dict(v)
        if len(d)!=len(v):raise ValueError(BAD)
        return d
    if type(raw) is not str or len(raw)>LIMIT:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>60:raise ValueError(BAD)
    for k,row in d.items():
        if (type(row) is not list or len(row) not in (6,7) or len(row)==7 and not (sha(row[6]) or row[6]==ORDERED) or not all(sha(x) for x in row[:3])
            or k!=rowkey(*row[:3]) or row[3] not in ("accept","reject")
            or type(row[4]) is not int or not 0<row[4]<4102444800000
            or (not sha(row[5]) if row[3]=="accept" else row[5] is not None)):raise ValueError(BAD)
    return d

def active(row,now):return 0<=now-row[4]<TTL

def preference(raw,project,ctx,df,now):
    if not sha(ctx):return None
    row=load(raw).get(rowkey(project,ctx,df))
    return row[3] if row and ordered(row) and active(row,now) else None

def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(LIMIT+1,KEY)).fetchone()
    return row[0] if row else "{}"
def persist(chat,raw,d):
    updated=json.dumps(d,separators=(",",":"));load(updated)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:raise ValueError(STALE)

def selection(raw,project,anchor):
    if (not isinstance(anchor,dict) or anchor.get("kind")!="local_chat_history" or anchor.get("scope")!="intent_selected067"
        or anchor.get("context_version")!=ORDERED or anchor.get("project")!=project or anchor.get("version")!=digest(raw) or not sha(anchor.get("context"))
        or not sha(anchor.get("definition")) or not isinstance(anchor.get("key"),str)):return None
    row=lessons.load(raw).get(project,{}).get(anchor["key"])
    if not row or definition(row)!=anchor["definition"] or not lessons.phrase_ok(row[0]):return None
    try:
        plan,fp,path=lessons.target(row[1])
        if fp!=row[2]:return None
    except (ValueError,TypeError,KeyError,UnicodeError):return None
    return row,plan,path

def before(chat,mode,anchor):
    if mode!="accept":return anchor,None,None
    rows=chat.db.execute("""SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m
        LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 3""").fetchall()
    if (len(rows)!=3 or [r[0] for r in rows]!=["assistant","user","assistant"] or any(r[2] for r in rows)
        or not isinstance(anchor,dict) or anchor.get("kind")!="project_read" or anchor.get("project")!=chat.project_key()):return None,None,None
    try:return json.loads(rows[2][3]),rows[1][1],rows[0][1]
    except (ValueError,TypeError,RecursionError):return None,None,None

def handle(chat,mode,prior,clock=now_ms):
    try:
        raw=stored(chat);d=load(raw);project=chat.project_key();now=clock()
        if mode=="list":
            all_rows=[r for r in d.values() if r[0]==project and active(r,now)]
            rows=[r for r in all_rows if ordered(r)]
            note=(f" Starsze wybory ({len(all_rows)-len(rows)}) pozostają w pamięci, ale nie znam ich dokładnego sformułowania; potwierdź ponownie, aby zmienić ranking." if len(rows)!=len(all_rows) else "")
            return f"Wybory odczytów tego projektu (ważne 30 dni): trafne {sum(r[3]=='accept' for r in rows)}, odrzucone {sum(r[3]=='reject' for r in rows)}. Dokładny wybór dotyczy tego samego sformułowania i definicji. Nie jest to trening wag."+note
        if mode=="clear":
            d={k:r for k,r in d.items() if r[0]!=project};answer="Usunąłem wybory zapamiętanych odczytów tego projektu. Same skróty bez zmian."
        else:
            anchor,manual,output=prior
            lr=lessons.stored(chat);selected=selection(lr,project,anchor)
            if selected is None:return BAD
            row,plan,path=selected
            if not lessons.existing_path(chat.s.w,path):return STALE
            evidence=None
            if mode=="accept":
                if manual!=row[1] or not lessons.baseline.valid_result(plan[0][0],output):return BAD
                measured=lessons.baseline.observe(chat.s.w,plan)
                if len(measured)!=1 or measured[0][2] is None or measured[0][3]!=output:return STALE
                evidence=measured[0][2]
            elif mode!="reject":return BAD
            # Recheck selection after bounded evidence check; only exact matching current data.
            if lr!=lessons.stored(chat) or project!=chat.project_key() or not lessons.existing_path(chat.s.w,path):return STALE
            k=rowkey(project,anchor["context"],anchor["definition"])
            d={i:r for i,r in d.items() if active(r,now)}
            if k not in d and len(d)>=60:return "Pamięć wyborów odczytów jest pełna. Usuń wybory tego projektu albo poczekaj na wygaśnięcie."
            d[k]=[project,anchor["context"],anchor["definition"],mode,now,evidence,ORDERED]
            answer=("Zapamiętałem trafny wybór na 30 dni. Potwierdziłem dokładny odczyt i kompletne zgodne dane; zapisałem tylko odciski." if mode=="accept"
                    else "Zapamiętałem odrzucenie tej propozycji na 30 dni. To Twoja preferencja, nie dowód błędu narzędzia.")
            answer+=" Dokładny wybór dotyczy tego samego sformułowania i tej samej definicji. Nie uruchamiam zapisanych odczytów."
        if project!=chat.project_key() or raw!=stored(chat):return STALE
        persist(chat,raw,d);return answer
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return BAD
