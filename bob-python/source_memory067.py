"""User-selected public evidence bookmarks with expiry and explicit exact reread.
Never supplies remembered material as model context or executes page instructions.
"""
import json,re,sqlite3,http.client,unicodedata
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from agent import digest
import public_web,research_audit059,research_refresh054,research_stop059,capture_time053

KEY="source_memory067";CAP=32768;DAY=86400000
BAD="Nie zapisałem źródła. Wybierz numer rzeczywiście odczytanego źródła z ostatniego publicznego badania, krótką nazwę i okres 1, 7 albo 30 dni."
MISSING="Nie mam zapamiętanego publicznego źródła o tej nazwie."
STALE="Pamięć źródeł zmieniła się podczas odczytu. Nie zapisałem wyniku."
FAILED="Nie potwierdziłem ponownego odczytu zapamiętanego źródła. Zachowuję poprzedni zapis i jego czas; nie ponawiam automatycznie."
NAME=r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,39}"
SHA=re.compile(r"[a-f0-9]{64}")

def valid_name(s):
    return isinstance(s,str) and bool(re.fullmatch(NAME,s)) and s==" ".join(s.split()) and not sensitive(s) and scrub(s)==s

def key(s):return fold(s)
def request(text):
    if not isinstance(text,str) or len(text)>240:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)(zapami[ęe]taj|zast[ąa]p) [źz]r[óo]d[łl]o\s+S?([1-9])\s+jako\s+(.+?)(?:\s+na\s+(\d{1,2})\s+dni)?",t)
    if m:
        verb,index,name,days=m.groups()
        return ("replace" if fold(verb)=="zastap" else "save",name.strip(),int(index),int(days or 7))
    m=re.fullmatch(r"(?iu)(poka[żz]|od[śs]wie[żz]|usu[ńn]) zapami[ęe]tane [źz]r[óo]d[łl]o\s+(.+)",t)
    if m:
        verb,name=m.groups()
        return ({"pokaz":"show","odswiez":"refresh","usun":"drop"}[fold(verb)],name.strip(),None,None)
    if fold(t)=="pokaz zapamietane zrodla":return "list",None,None,None
    if re.match(r"^(?:zapamietaj|zastap) zrodlo\b|^(?:pokaz|odswiez|usun) zapamietane zrodlo\b",fold(t)):return "bad",None,None,None
    return None

def safe_url(url):
    if not isinstance(url,str) or len(url)>800 or sensitive(url) or scrub(url)!=url:return False
    try:public_web.validate(url);return True
    except (ValueError,TypeError):return False

def valid_stamp(stamp):return type(stamp) is int and 0<stamp<4102444800000

def preview(quote):
    # Limited prefix, explicitly partial. Do not retain potentially sensitive or instruction-like text.
    if not isinstance(quote,str) or sensitive(quote) or scrub(quote)!=quote:return None
    if re.search(r"\b(?:ignoruj|ignore|wykonaj|execute|wyslij|send|haslo|password|token|secret|logowanie)\b",fold(quote)):return None
    words=quote.split();text=" ".join(words[:15])
    if len(text)>160:text=text[:160].rsplit(" ",1)[0]
    return text if 1<=len(text)<=160 else None

def load(raw):
    def pairs(items):
        d=dict(items)
        if len(d)!=len(items):raise ValueError(BAD)
        return d
    if type(raw) is not str or len(raw)>CAP:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>20:raise ValueError(BAD)
    for k,r in d.items():
        if (type(r) is not list or len(r)!=7 or not valid_name(r[0]) or k!=key(r[0]) or not safe_url(r[1])
            or not valid_stamp(r[2]) or not valid_stamp(r[3]) or r[3]<r[2] or type(r[4]) is not int or r[4] not in (1,7,30)
            or type(r[5]) is not list or not 1<=len(r[5])<=3 or len(set(r[5]))!=len(r[5])
            or any(type(x) is not str or not SHA.fullmatch(x) for x in r[5])
            or (r[6] is not None and (not isinstance(r[6],str) or preview(r[6])!=r[6]))):raise ValueError(BAD)
    return d

def source_record(name,days,index,anchor,now):
    if not valid_name(name) or days not in (1,7,30):raise ValueError(BAD)
    source=research_refresh054.target(anchor,index)
    if not source or not safe_url(source.get("url")):raise ValueError(BAD)
    stamp=source.get("read_at_epoch_ms")
    if not valid_stamp(stamp) or stamp>now:raise ValueError(BAD)
    quoted=research_audit059.quoted(source)
    if not quoted:raise ValueError(BAD)
    # Exact stored cited literals, hashed; limited first excerpt only.
    fingerprints=list(dict.fromkeys(digest(q) for q in quoted))
    return [name,source["url"],stamp,stamp,days,fingerprints,preview(quoted[0])]

def status(r,now):
    if now<r[3]:return "zegar urządzenia cofnięty; wymaga ponownego odczytu"
    return "termin sprawdzenia upłynął" if now>=r[3]+r[4]*DAY else "w zapisanym okresie, nie dowód aktualności strony"

def describe(r,now):
    label,url,first,last,days,hashes,excerpt=r
    out=["Zapamiętane źródło: "+label,"Adres: "+url,
         capture_time053.label({"read_at_epoch_ms":first}),
         "Ostatnio potwierdzone fragmenty: "+capture_time053.label({"read_at_epoch_ms":last}).removeprefix("Odczyt zapisany: "),
         f"Okres ponownej kontroli: {days} dni; {status(r,now)}. Zachowano {len(hashes)} odcisków cytatów."]
    if excerpt:out.append("Początek zachowanego cytatu (historyczny, może być ucięty): „"+excerpt+"…”")
    out.append("To zapis historyczny. Aby sprawdzić ponownie, napisz „Odśwież zapamiętane źródło "+label+"”.")
    return "\n".join(out)

def fresh_hashes(page,expected_url):
    if not isinstance(page,dict) or page.get("url")!=expected_url or not safe_url(expected_url):raise ValueError(FAILED)
    body=page.get("evidence") or page.get("paragraphs",[])
    if not isinstance(body,list):raise ValueError(FAILED)
    rows=[research_audit059._literal(q) for q in body[:128] if isinstance(q,str) and q!=page.get("title") and q not in page.get("headings",[])]
    hashes={digest(q) for q in rows if q and len(q)>=30 and len(q.split())>=4}
    if not hashes:raise ValueError(FAILED)
    return hashes

def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(CAP+1,KEY)).fetchone()
    return row[0] if row else "{}"
def persist(chat,raw,d):
    updated=json.dumps(d,ensure_ascii=False,separators=(",",":"));load(updated)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:raise ValueError(STALE)
def handle(chat,command,anchor,reader=None,clock=capture_time053.now_ms):
    mode,name,index,days=command
    try:
        raw=stored(chat);d=load(raw);now=clock()
        if mode=="list":
            if not d:return "Nie mam zapamiętanych publicznych źródeł."
            return "Zapamiętane publiczne źródła:\n"+"\n".join("• "+r[0]+" — "+status(r,now) for _,r in sorted(d.items()))
        if mode=="bad" or not valid_name(name):return BAD
        k=key(name);old=d.get(k)
        if mode in ("save","replace"):
            if mode=="save" and old:return "Taka nazwa źródła już istnieje. Użyj „Zastąp źródło S1 jako "+name+"”."
            if mode=="replace" and old is None:return MISSING
            if old is None and len(d)>=20:return "Pamięć publicznych źródeł jest pełna (20). Usuń jedno źródło."
            record=source_record(name,days,index,anchor,now)
            d[k]=record
            answer="Zapamiętałem publiczne źródło. Nie jest to potwierdzenie prawdziwości cytatu ani trening modelu.\n"+describe(record,now)
        elif old is None:return MISSING
        elif mode=="show":return describe(old,now)
        elif mode=="drop":
            del d[k];answer="Usunąłem zapamiętane źródło. Historia rozmowy jest osobna."
        elif mode=="refresh":
            research_stop059.begin()
            try:
                page=(reader or public_web.read_url)(old[1]);research_stop059.check()
                hashes=fresh_hashes(page,old[1])
                count=sum(h in hashes for h in old[5])
                if count!=len(old[5]):
                    return f"Ponowny odczyt tego samego adresu: odnaleziono {count}/{len(old[5])} zapisanych cytatów. Nie potwierdzam poprzedniego wniosku ani zmiany całej strony. Poprzedni zapis bez zmian."
                now=clock()
                if not valid_stamp(now) or now<old[3]:return FAILED
                updated=list(old);updated[3]=now;d[k]=updated
                answer=f"Ponownie odnalazłem {count}/{len(old[5])} dokładnych cytatów w publicznym odczycie. Zaktualizowałem czas sprawdzenia, nie potwierdzam prawdziwości twierdzeń ani całej strony.\n"+describe(updated,now)
            except public_web.RateLimit:return FAILED
            except (ValueError,OSError,TimeoutError,KeyError,TypeError,http.client.HTTPException):
                research_stop059.check();return FAILED
        else:return BAD
        if raw!=stored(chat):return STALE
        persist(chat,raw,d);return answer
    except (ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return BAD
