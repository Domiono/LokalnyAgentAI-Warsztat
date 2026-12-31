"""Explicit question-scoped exclusion preferences for genuinely read public evidence.
No truth judgment, global blacklist, stored query/body, or automatic search modification.
"""
import json,re,sqlite3,unicodedata
from natural_chat import fold
from agent import digest
from personal_memory import sensitive
from project_read import scrub
import source_memory067 as memory,research_refine061 as refine,research_refresh054 as refresh,research_audit059 as audit
import public_web,research,research_more054,capture_time053
KEY="source_rejection069";TTL=30*86400000;LIMIT=40
BAD="Nie potwierdziłem publicznego pytania lub rzeczywiście odczytanego źródła. Nie zmieniłem lokalnych odrzuceń."
STALE="Pamięć odrzuconych źródeł zmieniła się podczas kontroli. Nie potwierdzam wyniku."
MISSING="Nie mam aktywnych odrzuconych źródeł dla dokładnie tego pytania. Zwykłe wyszukiwanie pozostaje bez zmian."
def request(text):
    if not isinstance(text,str) or len(text)>260:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)(?:odrzu[ćc]|pomi[ńn]) [źz]r[óo]d[łl]o S?([1-9]) dla tego pytania",t)
    if m:return 'reject',int(m[1])
    if fold(t)=="ponow bez odrzuconych zrodel":return 'repeat',None
    m=re.fullmatch(r"(?iu)przeszukaj internet (.+) bez odrzuconych [źz]r[óo]de[łl]",t)
    if m:return 'repeat',m[1]
    m=re.fullmatch(r"(?iu)usu[ńn] odrzucenia [źz]r[óo]de[łl] dla (.+)",t)
    if m:return 'clear',m[1]
    return None
def topic(q):
    if not isinstance(q,str) or sensitive(q) or scrub(q)!=q:return None
    q=refine.safe(q)
    if not q:return None
    return digest("source-question069\n"+" ".join(unicodedata.normalize("NFC",q).lower().split()))
def context(a):
    if not isinstance(a,dict) or a.get('kind')!='research' or a.get('research_provider061','web')!='web' or any(k in a for k in ('research_site','research_direct','research_bundle','verification_claim066')):return None
    q=a.get('research_query')
    return q if topic(q) else None
def canonical(url):
    if not memory.safe_url(url):raise ValueError(BAD)
    host,path=public_web.validate(url);return "https://"+host+path
def load(raw):
    def pairs(xs):
        d=dict(xs)
        if len(d)!=len(xs):raise ValueError(BAD)
        return d
    if not isinstance(raw,str) or len(raw)>50000:raise ValueError(BAD)
    data=json.loads(raw,object_pairs_hook=pairs)
    if not isinstance(data,dict) or len(data)>LIMIT:raise ValueError(BAD)
    for k,r in data.items():
        if not isinstance(r,list) or len(r)!=5 or not isinstance(r[0],str) or not memory.SHA.fullmatch(r[0]) or canonical(r[1])!=r[1] or k!=digest(r[0]+"\n"+r[1]) or not memory.valid_stamp(r[2]) or not memory.valid_stamp(r[3]) or r[3]<r[2] or not isinstance(r[4],str) or not memory.SHA.fullmatch(r[4]):raise ValueError(BAD)
    return data
def active(r,now):return 0<=now-r[3]<TTL
def record(a,index,now):
    q=context(a);r=refresh.target(a,index)
    if not q or not r or not memory.valid_stamp(r.get('read_at_epoch_ms')) or r['read_at_epoch_ms']>now:raise ValueError(BAD)
    quotes=audit.quoted(r)
    if not quotes:raise ValueError(BAD)
    key=topic(q);url=canonical(r['url'])
    return [key,url,r['read_at_epoch_ms'],now,digest(quotes[0])]
def stored(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(KEY,)).fetchone()
    return row[0] if row else "{}"
def persist(chat,raw,new):
    value=json.dumps(new,separators=(",",":"));load(value)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(value,KEY,raw)).rowcount!=1:raise ValueError(STALE)
def handle(chat,cmd,a,progress,preview,clock=capture_time053.now_ms):
    mode,arg=cmd
    try:
        raw=stored(chat);data=load(raw);now=clock()
        if mode=='reject':
            row=record(a,arg,now);k=digest(row[0]+"\n"+row[1])
            data={k:r for k,r in data.items() if active(r,now)}
            if k not in data and len(data)>=LIMIT:return chat.result("Pamięć odrzuceń pełna. Usuń odrzucenia dla niepotrzebnego pytania.",anchor=a)
            data[k]=row;persist(chat,raw,data)
            return chat.result("Zapamiętałem odrzucenie tego publicznego adresu na 30 dni dla dokładnie tego pytania. To Twój wybór, nie dowód fałszu. Napisz „Ponów bez odrzuconych źródeł”, by wyszukać z tym wyłączeniem. Zwykłe wyszukiwanie pozostaje bez zmian.",anchor=a)
        q=arg if arg is not None else context(a);key=topic(q)
        if not key:return chat.result(BAD)
        if mode=='clear':
            updated={k:r for k,r in data.items() if r[0]!=key};persist(chat,raw,updated)
            return chat.result("Usunąłem odrzucenia dla dokładnie tego pytania. Zwykłe źródła ponownie dostępne.")
        if mode!='repeat':return chat.result(BAD)
        excluded=[r[1] for r in data.values() if r[0]==key and active(r,now)]
        if not excluded:return chat.result(MISSING)
        q=refine.safe(q);answer,links,sources=research.run(q,q,progress=progress,preview=preview,exclude=excluded,prefer_full=True)
        if raw!=stored(chat):return chat.result(STALE)
        if any(canonical(u) in excluded for u in links) or any(canonical(r['url']) in excluded for r in sources):return chat.result("Nie potwierdziłem wyłączenia odrzuconego adresu. Nie przedstawiam tych wyników.")
        header=f"Powtórne publiczne wyszukiwanie z Twoim wyłączeniem: {len(excluded)} zapisanych adresów dla dokładnie tego pytania. To preferencja, nie ocena prawdziwości.\n"
        return chat.result(header+answer,anchor=research_more054.anchor(q,links,sources))
    except (ValueError,TypeError,KeyError,OSError,sqlite3.Error,RecursionError):return chat.result(BAD)
