"""Resolve a missing new filename for one already-verified learned intent.
Metadata-only complete inventory, explicit choice authorizes exactly one read.
"""
from pathlib import Path
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from agent import digest
import intent_slot069 as slot
import intent_corrections066 as lessons
import intent_health067 as health
import routine_baseline065 as baseline
import semantic_file_scope068 as sem
import measurement_follow067 as context
KEY='intent_scope069'
HOLD="Nie potwierdziłem kompletnego zestawu nowych plików dla zapamiętanego odczytu. Podaj dokładną nazwę pliku; niczego jeszcze nie odczytałem."
STALE="Lista plików lub zapamiętane znaczenie zmieniły się. Ponów pytanie; niczego jeszcze nie odczytałem."
def parse(text):
    if not isinstance(text,str) or len(text)>350 or sensitive(text) or scrub(text)!=text or any(ord(c)<32 for c in text):return None
    m=re.fullmatch(rf"(?iu){slot.LEAD}\s+(.+?)\s+(?:w (?:nowym|innym) pliku|dla (?:nowego|innego) pliku)(?: (?:tego projektu|z (?:tego|bie[żz][ąa]cego) projektu))?[.!?]?",text.strip())
    return slot.body(m[1]) if m else None
def inventory(chat,ext):
    import research_stop059
    with research_stop059.local_goal_window068() as cancelled:return sem.inventory_exts(chat,(ext,),cancelled)
def prepare(chat,text,raw,hr,project):
    b=parse(text)
    if not b:return None,None
    try:
        candidates=slot.matching(raw,project,b)
        if not candidates:return None,None
        if len(candidates)!=1:return slot.AMBIG,None
        key,row=candidates[0]
        if health.blocked(hr,project,row):return health.HELD,None
        source,fp,path=lessons.target(row[1]);ext=Path(path).suffix.lower()
        if fp!=row[2] or ext not in ('.csv','.json','.glb','.zip','.png','.wav') or not lessons.existing_path(chat.s.w,path):return HOLD,None
        names=inventory(chat,ext)
        if names is None:return HOLD,None
        choices=[n for n in names if n.casefold()!=path.casefold()]
        if not 1<=len(choices)<=6:return HOLD,None
        plans=[]
        for n in choices:
            command,_,plan,_,dest=lessons.transfer_command(row,n)
            if dest!=n or not lessons.existing_path(chat.s.w,n):return HOLD,None
            plans.append((n,command,plan))
        if raw!=lessons.stored(chat) or hr!=health.stored(chat) or project!=chat.project_key():return STALE,None
        return None,(key,plans)
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):return HOLD,None
def anchor(raw,hr,project,text,p):
    key,plans=p
    return {"kind":"local_chat_history","scope":KEY,"project":project,"lesson":key,"source":digest(text),"version":digest(raw),"health":digest(hr),"options":[[path,digest(command)] for path,command,_ in plans]}
def suggest(chat,text):
    if not parse(text):return None
    raw=lessons.stored(chat);hr=health.stored(chat);project=chat.project_key()
    error,p=prepare(chat,text,raw,hr,project)
    if error:return chat.result(error)
    if not p:return None
    key,plans=p
    if len(plans)==1:
        msg="Znalazłem jeden inny plik tego samego typu dla zapamiętanego celu. Proponuję lokalny odczyt:\n"+plans[0][1]+"\nNapisz „Tak, odczytaj”."
    else:
        msg="Znalazłem inne pliki tego samego typu ("+str(len(plans))+") dla zapamiętanego celu. Nie zgaduję, który wybierasz:\n"+"\n".join(f"{i}. {command}" for i,(_,command,_) in enumerate(plans,1))+"\nNapisz np. „Odczytaj plik 2”, aby wykonać wyłącznie ten odczyt."
    return chat.result(msg+" Nie odczytałem jeszcze treści.",anchor=anchor(raw,hr,project,text,p))
def choice(text):
    t=slot.norm(text)
    if t in slot.DECLINE:return "cancel"
    if t in slot.ACCEPT:return 0
    m=re.fullmatch(r"odczytaj plik ([1-6])",t)
    return int(m[1]) if m else None
def confirm(chat,text,a):
    if not isinstance(a,dict) or a.get("scope")!=KEY:return None
    number=choice(text)
    if number is None:return None
    chat.add("user",text)
    if number=="cancel":return chat.result("Anulowałem zapamiętany odczyt. Niczego nie odczytałem.")
    try:
        raw=lessons.stored(chat);hr=health.stored(chat);project=chat.project_key()
        if chat.s.w.pending or chat.s.w.groups or a.get("project")!=project or a.get("version")!=digest(raw) or a.get("health")!=digest(hr):return chat.result(STALE)
        original=context.source_text(chat,a.get("source"));error,p=prepare(chat,original,raw,hr,project)
        if error or not p or anchor(raw,hr,project,original,p)!=a:return chat.result(STALE)
        plans=p[1]
        if number==0:
            if len(plans)!=1:return chat.result("Wybierz dokładnie jeden numer pliku. Niczego nie odczytałem.",anchor=a)
            number=1
        if not 1<=number<=len(plans):return chat.result("Wybierz dokładnie jeden numer pliku. Niczego nie odczytałem.",anchor=a)
        path,command,plan=plans[number-1];observed=baseline.observe(chat.s.w,plan)
        if len(observed)!=1 or observed[0][2] is None:return chat.result("Nie potwierdziłem bieżącego odczytu wybranego pliku. Nie zapisałem wyniku ani zmian.")
        error,live=prepare(chat,original,raw,hr,project)
        if error or live!=p:return chat.result("Zakres zmienił się podczas odczytu. Nie przedstawiam wyniku jako potwierdzonego.")
        return chat.result("Potwierdziłem zapamiętany odczyt dla wybranego pliku "+path+":\n"+observed[0][3]+"\nNie zmieniam zapamiętanego znaczenia ani pliku.",anchor={"kind":"project_read","project":project})
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):return chat.result(STALE)
