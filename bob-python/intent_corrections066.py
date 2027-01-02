"""Explicit project-local correction of a misunderstood read intent.
A learned phrase recommends exactly one verified read-only request; never runs
it on reuse, never fuzzy matches, never teaches model weights.
"""
import json,re,sqlite3,unicodedata,stat
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from agent import digest
from program_adapters import safe_path,clean_part
from project_routines065 import SHA
import readonly_batch065 as batch,routine_baseline065 as baseline
import intent_audit066,project_vocabulary065,project_routines065

KEY="intent_corrections066";LIMIT=100000
BAD="Nie zapisałem poprawki intencji. Podaj krótką niejednoznaczną frazę odczytu i jedno istniejące lokalne polecenie CSV, JSON, SHA-256 lub GLB. Niczego nie uruchamiam przez model ani sieć."
TRANSFER_BAD="Nie przeniosłem sprawdzonego odczytu. Wskaż dokładny zapamiętany skrót i inny plik tego samego typu w tym projekcie. Oba odczyty muszą być kompletne; nie przenoszę oczekiwanych sum SHA-256."
LAST_BAD="Nie zapamiętałem ostatniego odczytu. Bezpośrednio wcześniej musi być kompletny odczyt CSV, JSON, SHA-256 lub GLB w tym samym projekcie; jego bieżący wynik musi się zgadzać."
MISSING="Nie mam tej poprawki intencji w wybranym projekcie."
STALE="Poprawka intencji nie jest już potwierdzona: plik jest niedostępny albo zmieniło się rozpoznanie polecenia. Nie uruchamiam odczytu. Zastąp lub usuń poprawkę."
PHRASE=re.compile(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 -]{3,99}")
LEAD=re.compile(r"^(?:sprawdz|pokaz|podsumuj|policz|ile|jaki|jaka|jakie|odczytaj|zweryfikuj) ")
MUTATION=re.compile(r"\b(?:usun|skasuj|zapisz|nadpisz|zmien|napraw|popraw|uruchom|wyslij|opublikuj|zainstaluj|pobierz|przenies|wygeneruj|wykonaj|github|internet|token|haslo)\b")
KINDS={"csv","json","hash","glb"}
def clean_phrase(text):
    return " ".join(unicodedata.normalize("NFC",text.strip()).split()).rstrip(" .!?")
def key(text):return clean_phrase(text).lower()
def phrase_shape(text):
    if not isinstance(text,str) or len(text)>120 or any(ord(c)<32 or ord(c)==127 for c in text):return False
    s=clean_phrase(text);f=fold(s)
    return bool(PHRASE.fullmatch(s) and 2<=len(s.split())<=10 and LEAD.match(f) and not MUTATION.search(f) and not sensitive(s) and scrub(s)==s)
def phrase_ok(text):
    if not phrase_shape(text) or intent_audit066.route(text)[0]!="F":return False
    import learning_audit068,tool_catalog058,tool_selfcheck065,model_evaluation065,intent_benchmark066,artifact_intent065,project_regression059,personal_memory,intent_health067
    if (project_vocabulary065.request(text) is not None or project_routines065.request(text) is not None
        or learning_audit068.request(text) is not None or tool_catalog058.request(text) is not None or tool_selfcheck065.request(text)
        or model_evaluation065.request(text) is not None or intent_benchmark066.request(text) is not None
        or artifact_intent065.request(text) is not None or project_regression059.request(text)
        or personal_memory.command(text) is not None or intent_health067.request(text) is not None):return False
    return batch.plan([text])[0] is None
def target(text):
    if not isinstance(text,str) or not 1<=len(text)<=200 or not text==text.strip() or any(ord(c)<32 or ord(c)==127 for c in text) or ";" in text or sensitive(text) or scrub(text)!=text:raise ValueError(BAD)
    plan,error=batch.plan([text])
    if error or plan is None or len(plan)!=1 or plan[0][0] not in KINDS:raise ValueError(BAD)
    path=plan[0][1][0]
    if (not isinstance(path,str) or not re.fullmatch(r"[A-Za-z0-9_./ -]{1,160}",path)
        or len(path.split("/"))>8 or not all(clean_part(p) for p in path.split("/"))):raise ValueError(BAD)
    fingerprint=digest(json.dumps([plan[0][0],list(plan[0][1])],ensure_ascii=False,separators=(",",":")))
    return plan,fingerprint,path
def request(text):
    if not isinstance(text,str) or len(text)>450:return None
    t=text.strip()
    m=re.fullmatch(r"(?iu)zaproponuj odczyt\s+(.+?)\s+dla pliku\s+(.+)",t)
    if m:return "transfer",clean_phrase(m[1]),m[2].strip()
    if fold(t).startswith("zaproponuj odczyt"):return "bad",None,None
    m=re.fullmatch(r"(?iu)zapamiętaj ten odczyt jako\s*:\s*(.+)|zapamietaj ten odczyt jako\s*:\s*(.+)",t)
    if m:return "last",clean_phrase(m[1] or m[2]),None
    if fold(t).startswith("zapamietaj ten odczyt jako"):return "bad",None,None
    m=re.fullmatch(r"(?iu)(?:naucz si[ęe]|zapisz|zastąp|zastap) poprawk[ęei] intencji\s*:\s*(.*?)\s*=>\s*(.+)",t)
    if m:return ("replace" if fold(t).startswith("zastap") else "save",clean_phrase(m[1]),m[2].strip())
    # Malformed explicit teaching must be held, not dispatched as a task.
    if re.match(r"(?iu)^(?:naucz si[ęe]|zapisz|zastąp|zastap) poprawk[ęei] intencji\b",t):return "bad",None,None
    m=re.fullmatch(r"(?iu)(?:usuń|usun) poprawk[ęei] intencji\s*:\s*(.+)",t)
    if m:return "drop",clean_phrase(m[1]),None
    if fold(t).rstrip(" .!?") in ("pokaz poprawki intencji","pokaz zapamietane poprawki intencji"):return "list",None,None
    return None
def load(raw):
    def pairs(v):
        d=dict(v)
        if len(d)!=len(v):raise ValueError(BAD)
        return d
    if type(raw) is not str or len(raw)>LIMIT:raise ValueError(BAD)
    d=json.loads(raw,object_pairs_hook=pairs)
    if type(d) is not dict or len(d)>8:raise ValueError(BAD)
    for project,rows in d.items():
        if not SHA.fullmatch(project) or type(rows) is not dict or len(rows)>12:raise ValueError(BAD)
        for k,r in rows.items():
            if (type(r) is not list or len(r)!=3 or not phrase_shape(r[0]) or k!=key(r[0]) or type(r[1]) is not str
                or not 1<=len(r[1])<=200 or sensitive(r[1]) or scrub(r[1])!=r[1] or type(r[2]) is not str or not SHA.fullmatch(r[2])):raise ValueError(BAD)
    return d
def stored(chat):
    row=chat.db.execute("SELECT substr(value,1,?) FROM chat_options WHERE name=?",(LIMIT+1,KEY)).fetchone()
    return row[0] if row else "{}"
def persist(chat,raw,d):
    updated=json.dumps(d,ensure_ascii=False,separators=(",",":"));load(updated)
    with chat.db:
        chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,"{}"))
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:raise ValueError(BAD)
class _ReverifyStale(ValueError):pass

def source_identity(w,path):
    try:
        p=safe_path(w.root,path);t=p.stat(follow_symlinks=False)
        if not stat.S_ISREG(t.st_mode) or t.st_ino<=0 or getattr(t,"st_file_attributes",0)&getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):raise ValueError(STALE)
        return (str(p),t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns)
    except (ValueError,OSError):raise _ReverifyStale(STALE) from None

def persist_reverified(chat,raw,d,project,health_raw,health_updated,path,identity):
    """Same existing two option rows, exact CAS within one SQLite transaction."""
    import intent_health067 as health
    updated=json.dumps(d,ensure_ascii=False,separators=(",",":"));load(updated);health.load(health_updated)
    with chat.db:
        if project!=chat.project_key() or raw!=stored(chat) or health_raw!=health.stored(chat) or source_identity(chat.s.w,path)!=identity:raise _ReverifyStale(STALE)
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(updated,KEY,raw)).rowcount!=1:raise _ReverifyStale(STALE)
        if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(health_updated,health.KEY,health_raw)).rowcount!=1:raise _ReverifyStale(STALE)
        if project!=chat.project_key() or source_identity(chat.s.w,path)!=identity:raise _ReverifyStale(STALE)

def existing_path(w,path):
    return safe_path(w.root,path).is_file()
def transfer_command(old,new_path):
    """Build fresh canonical command from typed parser arguments, never substitute free text."""
    if (not isinstance(new_path,str) or not re.fullmatch(r"[A-Za-z0-9_./-]{1,160}",new_path)
        or len(new_path.split("/"))>8 or not all(clean_part(p) for p in new_path.split("/"))
        or sensitive(new_path) or scrub(new_path)!=new_path):raise ValueError(TRANSFER_BAD)
    plan,fingerprint,old_path=target(old[1])
    if fingerprint!=old[2] or old_path==new_path:raise ValueError(TRANSFER_BAD)
    kind,args,_=plan[0]
    # Hash comparison binds one expected digest to the original file only.
    if kind=="hash" and args[1] is not None:raise ValueError(TRANSFER_BAD)
    if kind=="hash":
        from pathlib import PurePosixPath
        if PurePosixPath(old_path).suffix.lower()!=PurePosixPath(new_path).suffix.lower():raise ValueError(TRANSFER_BAD)
        command="Oblicz SHA-256 pliku "+new_path
    elif kind=="csv":command="Podsumuj kolumnę "+args[1]+" w pliku "+new_path
    elif kind=="json":command="Sprawdź duplikaty kluczy w pliku "+new_path
    elif kind=="glb":command="Sprawdź wymiary siatek GLB w pliku "+new_path
    else:raise ValueError(TRANSFER_BAD)
    new_plan,_,parsed_new=target(command)
    if parsed_new!=new_path or new_plan[0][0]!=kind or tuple(new_plan[0][1][1:])!=tuple(args[1:]):raise ValueError(TRANSFER_BAD)
    return command,plan,new_plan,old_path,new_path

def transfer(chat,old,path,project,raw):
    if old is None:return MISSING
    try:
        command,source,new,source_path,dest_path=transfer_command(old,path)
        if not existing_path(chat.s.w,source_path) or not existing_path(chat.s.w,dest_path):return TRANSFER_BAD
        for plan in (source,new):
            observations=baseline.observe(chat.s.w,plan)
            if len(observations)!=1 or observations[0][2] is None:return TRANSFER_BAD
        if (project!=chat.project_key() or raw!=stored(chat) or not existing_path(chat.s.w,source_path)
            or not existing_path(chat.s.w,dest_path) or transfer_command(old,path)[0]!=command):return STALE
        return ("Przeniosłem sprawdzony sposób odczytu na "+dest_path+". Potwierdziłem kompletne lokalne odczyty obu plików; nie kopiuję wartości ani nie zmieniam pamięci. Zalecane polecenie:\n"+command+
                "\nWyślij je, jeśli chcesz zobaczyć bieżący wynik. Nie wykonuję go automatycznie po tej sugestii.")
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError):return TRANSFER_BAD

def resolve_last(chat,cmd,anchor):
    """Only immediate raw user/assistant pair with host-owned project anchor."""
    if cmd[0]!="last":return cmd,None
    if not isinstance(anchor,dict) or anchor.get("kind")!="project_read" or anchor.get("project")!=chat.project_key():
        return ("last",cmd[1],None),None
    rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
    if len(rows)!=2 or [r[0] for r in rows]!=["assistant","user"] or any(r[2] for r in rows):return cmd,None
    result,command=rows[0][1],rows[1][1]
    try:
        plan,_,_=target(command)
        if not baseline.valid_result(plan[0][0],result):return cmd,None
        return ("last",cmd[1],command),result
    except (ValueError,TypeError,UnicodeError):return cmd,None

def handle(chat,cmd,expected=None):
    try:
        mode,phrase,command=cmd;raw=stored(chat);d=load(raw);project=chat.project_key()
        if not SHA.fullmatch(project):raise ValueError(BAD)
        rows=d.get(project,{})
        if mode=="last" and (expected is None or command is None):return LAST_BAD
        if mode=="list":
            if not rows:return "Nie mam zapisanych poprawek intencji w tym projekcie."
            out=["Poprawki intencji tego projektu (tylko zalecenia odczytu):"]
            for _,r in sorted(rows.items()):out.append("• "+r[0]+" → "+r[1])
            return "\n".join(out)+"\nAby usunąć, napisz „Usuń poprawkę intencji: [fraza]”. Nie uruchamiam zapisanych poleceń."
        if mode=="bad" or not phrase_shape(phrase):return BAD
        k=key(phrase);old=rows.get(k);health_raw=None;health_result=None;identity=None
        if mode=="transfer":
            if not phrase_ok(phrase):return TRANSFER_BAD
            return transfer(chat,old,command,project,raw)
        if mode=="drop":
            if old is None:return MISSING
            del rows[k]
            if not rows:d.pop(project,None)
            answer="Usunąłem poprawkę intencji. Pliki bez zmian."
        else:
            if mode not in ("save","replace","last") or not phrase_ok(phrase):return BAD
            if old is not None and mode in ("save","last"):return "Taka poprawka już istnieje. Użyj „Zastąp poprawkę intencji: [fraza] => [polecenie]”."
            if old is None and mode=="replace":return MISSING
            if old is None and (len(rows)>=12 or project not in d and len(d)>=8):return "Pamięć poprawek intencji jest pełna. Usuń niepotrzebną poprawkę."
            plan,fingerprint,path=target(command)
            if not existing_path(chat.s.w,path):return BAD
            replacement=[phrase,command,fingerprint]
            if mode=="replace" and old==replacement:
                import intent_health067 as health
                health_raw=health.stored(chat)
                if health.blocked(health_raw,project,replacement):identity=source_identity(chat.s.w,path)
            observations=baseline.observe(chat.s.w,plan)
            if len(observations)!=1 or observations[0][2] is None:return LAST_BAD if mode=="last" else BAD
            if mode=="last" and observations[0][3]!=expected:return LAST_BAD
            if not existing_path(chat.s.w,path) or target(command)[1]!=fingerprint:return STALE
            rows[k]=replacement;d[project]=rows
            answer=("Zapamiętałem skrót ostatniego odczytu. Potwierdziłem ten sam wynik w bieżącym projekcie. " if mode=="last" else "")+"Zapamiętałem poprawkę intencji dla tego projektu. Sprawdziłem jedno lokalne polecenie odczytu na istniejącym pliku, nie zapisuję wyniku. Gdy ponownie wpiszesz tę samą frazę, zaproponuję polecenie, nie uruchomię go automatycznie."
            if health_raw is not None:
                if health_raw!=health.stored(chat):return STALE
                health_result=health.reverified(health_raw,project,replacement,observations[0][2])
                if health_result is not None:
                    if identity is None or project!=chat.project_key() or source_identity(chat.s.w,path)!=identity:return STALE
                    health_updated,previous=health_result
                    answer+=" Wcześniejsza kontrola tej samej definicji: "+previous+". Po Twoim zastąpieniu mam jeden nowy kompletny odczyt; zaktualizowałem tylko ten zapis kontroli (czas i SHA-256 wyniku, bez wartości), nie przeprowadziłem pełnego audytu. Nie usuwam wcześniejszych wpisów rozmowy."
        if project!=chat.project_key() or raw!=stored(chat):return STALE
        if health_result is not None:persist_reverified(chat,raw,d,project,health_raw,health_result[0],path,identity)
        else:persist(chat,raw,d)
        return answer
    except _ReverifyStale:return STALE
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return BAD
def lookup(chat,text):
    if not phrase_shape(text):return None
    try:
        raw=stored(chat);project=chat.project_key()
        old=load(raw).get(project,{}).get(key(text))
        if old is None:return None
        # If a newer built-in parser now understands the phrase, don't replace it.
        if not phrase_ok(text):return None
        import intent_health067 as health
        try:
            hr=health.stored(chat)
            if health.blocked(hr,project,old):return health.HELD
        except (ValueError,TypeError,KeyError,sqlite3.Error):return health.BAD
        try:
            _,fingerprint,path=target(old[1])
            if fingerprint!=old[2] or not existing_path(chat.s.w,path):return STALE
        except (ValueError,OSError,TypeError,UnicodeError):return STALE
        if project!=chat.project_key() or raw!=stored(chat) or hr!=health.stored(chat):return STALE
        return ("Rozpoznałem Twoją wcześniejszą poprawkę intencji w tym projekcie. "
                "Ponownie potwierdziłem rozpoznanie polecenia i dostępność pliku. Zalecany odczyt:\n"+old[1]+
                "\nMożesz wysłać to dokładne polecenie. Jeszcze nie odczytuję zawartości ani nie zmieniam pliku.")
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return None
