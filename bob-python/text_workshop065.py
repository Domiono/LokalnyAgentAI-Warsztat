"""Exact local drafting, revision and undo within retained chat. Never edits files."""
import hashlib,json,re,uuid
from personal_memory import sensitive
from project_read import scrub
from natural_chat import fold
LIMIT=4000
HOLD="Nie ma aktualnego tekstu do redakcji. Napisz: Tekst do redakcji: ... lub poproś o tekst i wróć do niego."
BAD="Nie zmieniłem tekstu. Wskaż dokładny fragment, akapit lub nowe brzmienie."
MULTI="Fragment występuje więcej niż raz. Dopisz „wszędzie” albo „pierwsze wystąpienie”; niczego nie zmieniłem."
PRIVATE="Nie zapisuję tu danych dostępowych. Użyj zwykłego tekstu bez nich."
NO_UNDO="Nie widzę wcześniejszej wersji tego tekstu w bieżącej rozmowie."
QUOTE=r'(?:„([^”]{1,180})”|"([^"]{1,180})")'
MODE=r"(wszędzie|wszedzie|pierwsze wystąpienie|pierwsze wystapienie)"
def request(text):
    if not isinstance(text,str) or len(text)>8000:return None
    m=re.fullmatch(r"(?isu)(?:tekst do redakcji|oto mój tekst|oto moj tekst):[ \t]*(.*)",text.strip())
    if m:return ("import",m[1],None,"one")
    # Require explicit text scope; don't intercept ordinary code/file changes.
    m=re.fullmatch(rf"(?iu)w (?:tym |ostatnim )?tekście zamień (?:{MODE} )?{QUOTE} na {QUOTE}[.!?]?",text.strip())
    if not m:m=re.fullmatch(rf"(?iu)w (?:tym |ostatnim )?tekscie zamien (?:{MODE} )?{QUOTE} na {QUOTE}[.!?]?",text.strip())
    if m:
        mode=fold(m[1] or "one")
        return ("replace",m[2] or m[3],m[4] or m[5],mode)
    m=re.fullmatch(rf"(?iu)usuń z (?:tego |ostatniego )?tekstu (?:{MODE} )?fragment {QUOTE}[.!?]?",text.strip())
    if not m:m=re.fullmatch(rf"(?iu)usun z (?:tego |ostatniego )?tekstu (?:{MODE} )?fragment {QUOTE}[.!?]?",text.strip())
    if m:return ("replace",m[2] or m[3],"",fold(m[1] or "one"))
    m=re.fullmatch(r"(?iu)usu(?:ń|n) z (?:tego |ostatniego )?tekstu akapit (?:nr )?([1-9][0-9]?)[.!?]?",text.strip())
    if m:return ("paragraph",int(m[1]),None,"one")
    m=re.fullmatch(rf"(?iu)dodaj na ko(?:ń|n)cu (?:tego |ostatniego )?tekstu {QUOTE}[.!?]?",text.strip())
    if m:return ("append",m[1] or m[2],None,"one")
    if " ".join(fold(text).split()).rstrip(" .!?") in ("cofnij ostatnia redakcje tekstu","cofnij zmiane tekstu"):return ("undo",None,None,"one")
    return None
def valid(s):
    return isinstance(s,str) and 1<=len(s)<=LIMIT and bool(s.strip()) and not any(ord(c)<32 and c not in "\n\r\t" for c in s) and not sensitive(s) and scrub(s)==s
def digest(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
def retained(chat):
    floor=chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
    for content,raw in chat.db.execute("SELECT m.content,a.detail FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id WHERE m.role='assistant' AND m.id>? ORDER BY m.id DESC LIMIT 40",(floor,)):
        try:
            a=json.loads(raw)
            if isinstance(a,dict) and a.get("kind")=="writing" and valid(content):yield content,a
        except (ValueError,TypeError,RecursionError):continue
def version(a):
    v=a.get("draft_version065","")
    return v if isinstance(v,str) and (not v or re.fullmatch(r"[a-f0-9]{32}",v)) else None
def lookup(history,wanted,wanted_version=None):
    if not isinstance(wanted,str) or not re.fullmatch(r"[a-f0-9]{64}",wanted):return None
    if wanted_version is not None and (not isinstance(wanted_version,str) or wanted_version and not re.fullmatch(r"[a-f0-9]{32}",wanted_version)):return None
    result=None
    for text,a in history:
        if digest(text)!=wanted or version(a) is None or wanted_version is not None and version(a)!=wanted_version:continue
        # Older digest-only histories can contain distinct edits with equal
        # bytes; if no lineage ID is present, hold ambiguous versions.
        if result is not None and result[1]!=a:return None
        result=(text,a)
    return result
def repair_anchor(body,a):
    return {"kind":"text_repair065","draft_digest065":digest(body),"draft_version065":version(a)}
def source(chat,anchor):
    if not isinstance(anchor,dict):return None
    if anchor.get("kind")=="writing":
        row=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
        if row and row[0]=="assistant" and not row[2] and valid(row[1]):return row[1],anchor
    if anchor.get("kind")=="text_repair065":
        return lookup(retained(chat),anchor.get("draft_digest065"),anchor.get("draft_version065"))
    return None
def revise(old,cmd):
    mode,key,value,scope=cmd
    if mode=="replace":
        if not isinstance(key,str) or not key or key==value:return None,BAD
        n=old.count(key)
        if not n:return None,BAD
        if n>1 and scope=="one":return None,MULTI
        new=old.replace(key,value,-1 if scope=="wszedzie" else 1)
    elif mode=="append":new=old+"\n\n"+key
    elif mode=="paragraph":
        # At least two separated paragraphs; preserve original delimiters of others.
        separators=list(re.finditer(r"\r?\n[ \t]*\r?\n(?:[ \t]*\r?\n)*",old))
        starts=[0]+[m.end() for m in separators];ends=[m.start() for m in separators]+[len(old)]
        if len(starts)<2 or not 1<=key<=len(starts) or any(not old[a:b].strip() for a,b in zip(starts,ends)):return None,BAD
        start,end=(ends[key-2],ends[key-1]) if key==len(starts) else (starts[key-1],starts[key])
        new=old[:start]+old[end:]
    else:return None,BAD
    return (new,None) if valid(new) and new!=old else (None,PRIVATE if isinstance(new,str) and sensitive(new) else BAD)
def handle(chat,text,cmd,anchor):
    mode,key,_,_=cmd
    old=source(chat,anchor) if mode!="import" else None
    history=list(retained(chat)) if mode=="undo" else []
    chat.add("user",text)
    if mode=="import":
        if not valid(key):return chat.result(PRIVATE if isinstance(key,str) and sensitive(key) else BAD)
        return chat.result(key,anchor={"kind":"writing","draft_digest065":digest(key),"draft_version065":uuid.uuid4().hex})
    if old is None:return chat.result(HOLD)
    body,a=old;sha=digest(body)
    if mode=="undo":
        wanted=a.get("previous_digest065")
        found=lookup(history,wanted,a.get("previous_version065"))
        if found is None:return chat.result(NO_UNDO,anchor=repair_anchor(body,a))
        restored,oldanchor=found
        return chat.result(restored,anchor=oldanchor)
    new,error=revise(body,cmd)
    if error:return chat.result(error,anchor=repair_anchor(body,a))
    return chat.result(new,anchor={"kind":"writing","draft_digest065":digest(new),"draft_version065":uuid.uuid4().hex,"previous_digest065":sha,"previous_version065":version(a)})
