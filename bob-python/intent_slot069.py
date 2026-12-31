"""Use an already verified intent phrase with a new explicit typed filename.
Only neutral request envelopes are changed; the ordered learned body stays exact.
No fuzzy model matching, no file-content reads before explicit user confirmation.
"""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from agent import digest
import intent_corrections066 as lessons
import intent_health067 as health
import intent_retrieve066 as retrieve
import routine_baseline065 as baseline
import measurement_follow067 as context
KEY='intent_slot069'
HOLD="Nie potwierdziłem tej zapamiętanej intencji dla wskazanego pliku. Niczego nie odczytałem."
AMBIG="Kilka zapamiętanych znaczeń pasuje do tego sformułowania. Podaj dokładny odczyt; nie zgaduję i niczego nie odczytałem."
STALE="Propozycja zapamiętanego odczytu nie jest już aktualna. Ponów pytanie; niczego nie odczytałem."
ACCEPT={"tak odczytaj","tak, odczytaj","odczytaj ten plik"}
DECLINE={"nie","anuluj","nie, anuluj"}
# Only grammar-level wrappers; no semantic substitutions or stemming.
LEAD=r"(?:sprawd[źz]|poka[zż]|odczytaj|zweryfikuj|chcia[łl]bym zobaczy[ćc]|chcia[łl]abym zobaczy[ćc]|poprosz[ęe] o|prosz[ęe] poka[zż]|czy mo[zż]esz pokaza[ćc]|czy m[oó]g[łl]by[śs] pokaza[ćc]|czy mog[łl]aby[śs] pokaza[ćc])"
BODY=re.compile(r"[a-z0-9][a-z0-9 -]{3,99}")
DENY=re.compile(r"\b(?:nie|bez|zamiast|oprocz|chyba|gdyby|jesli|tylko|porownaj|roznica|i|oraz|potem)\b")
def body(text):
    if not isinstance(text,str):return None
    s=" ".join(fold(text).split())
    if not BODY.fullmatch(s) or DENY.search(s) or retrieve.BLOCK.search(s) or not 2<=len(s.split())<=9:return None
    return s
def learned_body(phrase):
    m=re.fullmatch(r"(?iu)(?:sprawd[źz]|poka[zż]|odczytaj|zweryfikuj) (.+)",lessons.clean_phrase(phrase))
    return body(m[1]) if m else None
def parse(text):
    if not isinstance(text,str) or len(text)>350 or sensitive(text) or scrub(text)!=text or any(ord(c)<32 for c in text):return None
    m=re.fullmatch(rf"(?iu){LEAD}\s+(.+?)\s+(?:w|dla|z) pliku\s+([A-Za-z0-9_./-]{{1,160}}\.[A-Za-z0-9]{{1,8}})[.!?]?",text.strip())
    if not m:return None
    b=body(m[1])
    if not b:return None
    return b,m[2]
def norm(text):return " ".join(fold(text).split()).rstrip(" .!?")
def matching(raw,project,b):
    return [(k,row) for k,row in lessons.load(raw).get(project,{}).items() if learned_body(row[0])==b and lessons.phrase_ok(row[0])]
def prepare(chat,text,raw,hr,project):
    q=parse(text)
    if not q:return None,None
    b,path=q
    try:
        candidates=matching(raw,project,b)
        if not candidates:return None,None
        if len(candidates)!=1:return AMBIG,None
        key,row=candidates[0]
        if health.blocked(hr,project,row):return health.HELD,None
        try:
            command,source,dest,old_path,new_path=lessons.transfer_command(row,path)
            if not lessons.existing_path(chat.s.w,old_path) or not lessons.existing_path(chat.s.w,new_path):return HOLD,None
        except (ValueError,OSError,TypeError,KeyError,UnicodeError):return HOLD,None
        if raw!=lessons.stored(chat) or hr!=health.stored(chat) or project!=chat.project_key():return STALE,None
        return None,(key,command,dest,new_path)
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):return HOLD,None
def suggest(chat,text):
    if not parse(text):return None
    raw=lessons.stored(chat);hr=health.stored(chat);project=chat.project_key()
    error,plan=prepare(chat,text,raw,hr,project)
    if error:return chat.result(error)
    if not plan:return None
    key,command,_,_=plan
    anchor={"kind":"local_chat_history","scope":KEY,"project":project,"lesson":key,"source":digest(text),"version":digest(raw),"health":digest(hr),"command":digest(command)}
    return chat.result("Rozpoznałem ten sam zapamiętany cel dla nowego pliku. Proponuję lokalny odczyt:\n"+command+"\nNapisz „Tak, odczytaj”, aby sprawdzić bieżący wynik. Nie odczytałem jeszcze treści.",anchor=anchor)
def confirm(chat,text,a):
    if not isinstance(a,dict) or a.get("scope")!=KEY:return None
    t=norm(text)
    if t not in ACCEPT|DECLINE:return None
    chat.add("user",text)
    if t in DECLINE:return chat.result("Anulowałem zapamiętany odczyt. Niczego nie odczytałem.")
    try:
        raw=lessons.stored(chat);hr=health.stored(chat);project=chat.project_key()
        if chat.s.w.pending or chat.s.w.groups or a.get("project")!=project or a.get("version")!=digest(raw) or a.get("health")!=digest(hr):return chat.result(STALE)
        original=context.source_text(chat,a.get("source"))
        error,plan=prepare(chat,original,raw,hr,project)
        if error or not plan:return chat.result(STALE)
        key,command,dest,path=plan
        if key!=a.get("lesson") or digest(command)!=a.get("command"):return chat.result(STALE)
        observations=baseline.observe(chat.s.w,dest)
        if len(observations)!=1 or observations[0][2] is None:return chat.result("Nie potwierdziłem bieżącego odczytu nowego pliku. Nie zapisałem wyniku ani zmian.")
        error,live=prepare(chat,original,raw,hr,project)
        if error or live!=plan:return chat.result("Zakres zmienił się podczas odczytu. Nie przedstawiam wyniku jako potwierdzonego.")
        return chat.result("Potwierdziłem zapamiętany odczyt dla nowego pliku "+path+":\n"+observations[0][3]+"\nNie zmieniam zapamiętanego znaczenia ani pliku.",anchor={"kind":"project_read","project":project})
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):return chat.result(STALE)
