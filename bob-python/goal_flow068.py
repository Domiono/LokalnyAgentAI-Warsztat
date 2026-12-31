"""Experimental, bounded Goal -> Plan -> Tools -> Evidence -> Recover loop.

Generic typed local-read orchestration; not arbitrary command execution.
Only the user's exact paths, or an exact metadata candidate the user selects,
can become tool inputs. All steps are preflighted before any content is read.
"""
from dataclasses import dataclass
import hashlib,re,json,os
from pathlib import Path
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import clean_part,safe_path
from artifact_intent065 import PATH,LABELS
import file_health067 as health
import file_selection067 as selection
import natural_read_plan066 as legacy_plan
import goal_contract068 as contract
import goal_revision068 as revision
import goal_metric_preference068 as pref
import goal_workflow_shape068 as shape
import portable_role069 as portable
import semantic_file_scope068 as sem
import goal_runner068 as lifecycle
import goal_recheck069 as recheck
from goal_read_runner068 import ChatStore
from readonly_batch065 import FAIL

# Cap goal size independently of model proposals.
MAX_TARGETS=6;MAX_STEPS=6
KINDS={k:ext for ext,ks in health.MAP.items() for k in ks}
KINDS["hash"]=None
HEALTH=health.MAP
TOOLS={k:{"suffix":ext,"label":LABELS[k],"effect":"read"} for k,ext in KINDS.items()}
# A host-owned semantic vocabulary of capability slots, not a set of full
# user-command templates. Unknown/combined intents need clarification.
MODES={"health":"podstawowa kontrola struktury/metadanych",
       "dimensions":"wymiary obrazu lub lokalnych siatek",
       "structure":"struktura danych CSV/JSON",
       "hash":"SHA-256 każdego pliku",
       "metadata":"metadane pliku",
       "audio":"cyfrowy pomiar próbek i przesterowań"}
READ_CUE=re.compile(r"\b(?:sprawdz\w*|obejrz\w*|ocen\w*|przeanaliz\w*|zweryfik\w*|czy|wiedziec|wiedz\w*|jakie|ile|kontrol\w*|poprawn\w*|w porzadku|co(?:s)? nie tak)\b")
# Require expected observable evidence. Mere filenames in examples, advice,
# hypothetical/runtime questions or aesthetic requests are not a file task.
INSPECT_CUE=re.compile(r"\b(?:sprawdz\w*|obejrz\w*|ocen\w*|przeanaliz\w*|zweryfik\w*|kontrol\w*|poprawn\w*|w porzadku|co(?:s)? nie tak|uszkodz\w*|wymiar\w*|rozdzielczosc\w*|sha-?256|sum\w* kontroln\w*|struktur\w*|metadan\w*|przester\w*|probk\w*)\b")
ADVICE=re.compile(r"\b(?:co zrobic[ ,]+zeby|jak zrobic[ ,]+zeby|co to jest|na przyklad|przykladow\w*|w tekscie|napisz zdanie|wyjasnij pojecie|czym sie rozni\w* format\w*|jak wyglada\w* format\w*)\b")
RUNTIME=re.compile(r"\b(?:podczas pracy|podczas uruchomienia|czy dziala\w* w grze|test dzialania|jak dziala\w* w silniku)\b")
SECOND_ACTION=re.compile(r"(?:[,;]\s*|\b(?:i|oraz|potem|nastepnie|a pozniej)\s+)(?:(?:od razu|potem|tez|takze)\s+)*(?:napisz|zrob|stworz|wygeneruj)\b")
LOCAL_CUE=re.compile(r"\b(?:plik\w*|projek\w*|folder\w*|obraz\w*|zdjeci\w*|dzwiek\w*|model\w*|tekstur\w*)\b")
PLURAL_CUE=re.compile(r"\b(?:pliki|plikow|plikami|plikach|obu|obydwu|kilka|paru|wszystkie|moje|nasze|te dwa|te trzy)\b")
WRITE=re.compile(r"\b(?:usun\w*|skasuj\w*|nadpisz\w*|zapisz\w*|uruchom\w*|wyslij\w*|opublikuj\w*|zainstaluj\w*|pobierz\w*|przenies\w*|edytuj\w*|napraw\w*|zmien\w*|generuj\w*|wygeneruj\w*|stworz\w*|utworz\w*|rozpakuj\w*|wyeksportuj\w*|wykonaj\w*)\b")
EXTERNAL=re.compile(r"https?://|\b(?:github|internet|online|przegladark\w*)\b")
COMPARE=re.compile(r"\b(?:porown\w*|czy sa takie same|taka sama|ten sam rozmiar|roznic\w*|identyczn\w*)\b")
COMPARISON_REF=re.compile(r"\b(?:porown\w*|zgodn\w*|oczekiwan\w*|referencyjn\w*|wzorcow\w*|taka\s+sama)\b")
HASH_CUE=re.compile(r"\b(?:sha-?256|sum\w*\s+kontroln\w*)\b")
NONREAD=re.compile(r"\b(?:gdyby\w*|jesli|jezeli|czy\s+mozna|w\s+przyszlosci|jak\s+(?:moge|mozna|powinienem)|projektowanie|projektuj|tworze|stworzyc|wygenerowac|narysowac|fotorealist\w*|poradz|doradz|inspiracj\w*)\b")
PRIVATE_PATH=re.compile(r"(?:hasl[oa]|kod(?:y)?[_ .-]*dostep|klucz[_ .-]*prywatn|dane[_ .-]*logowania)")
HEX_LITERAL=re.compile(r"(?<![a-fA-F0-9])[a-fA-F0-9]{64}(?![a-fA-F0-9])")
UNSUPPORTED_METRIC=re.compile(r"\b(?:podsumuj|sum\w* kolumn\w*|sredni\w*|minimum|maksimum|najwieksz\w*|najmniejsz\w*|oblicz|policz|statystyk\w*)\b")
NEGATED=re.compile(r"\b(?:niczego nie zmieniaj|nic nie zmieniaj|nie zmieniaj(?: plikow)?|nie zapisuj(?: plikow)?|bez (?:zmian|zapisu|modyfikacji|uruchamiania)|tylko odczyt|bez (?:rozpakowywania|wysylania|publikowania))\b")
MIXED="Nie rozpocząłem planu: opis łączy lokalny odczyt ze zmianą, uruchomieniem lub wysłaniem danych. Mogę najpierw sprawdzić pliki bez zmian."
HOLD="Nie potwierdziłem kompletnego, bezpiecznego planu lokalnego. Podaj dokładne nazwy i oczekiwany wynik; niczego jeszcze nie odczytałem."
LIMIT="Wybierz od jednego do sześciu plików i maksymalnie sześć podstawowych pomiarów. Nie zaczynam niepełnego planu."
GAP="To wyniki ograniczonych lokalnych odczytów, nie pełne potwierdzenie poprawności ani test działania programu. Nie uruchomiłem, nie rozpakowałem, nie wysłałem i nie zmieniłem plików."
RETRY="Nie mam potwierdzonego przerwanego planu tego celu w bieżącym projekcie."
SCOPE_KEY="goal_flow_scope068"
BUSY="Istnieje przerwany lokalny plan. Aby zachować jego potwierdzone wyniki, napisz „Wznów plan” albo „Odrzuć lokalny plan”."

@dataclass(frozen=True)
class Goal:
    mode:str
    targets:tuple[str,...]
    formats:tuple[str,...]
    reason:str=""
    expected:str|None=None
    paired:tuple[str,...]=()

@dataclass(frozen=True)
class Step:
    kind:str
    requested:str
    path:str
    expected:str|None=None
    @property
    def slots(self):return (self.path,self.expected) if self.kind=="hash" else (self.path,)

def sha(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
def valid_text(s):return isinstance(s,str) and 1<=len(s)<=1600 and not sensitive(s) and scrub(s)==s and not any(PRIVATE_PATH.search(fold(p)) for p in paths(s)) and not any(ord(c)<32 and c not in "\r\n\t" for c in s)
def lexical_path(p):
    return isinstance(p,str) and 1<=len(p)<=200 and ":" not in p and "\\" not in p and all(clean_part(s) for s in p.split("/")) and len(p.split("/"))<=8 and not sensitive(p) and scrub(p)==p and not PRIVATE_PATH.search(fold(p)) and Path(p).suffix.lower() in HEALTH
def paths(text):
    return tuple(dict.fromkeys(m[1].rstrip(".") for m in PATH.finditer(text)))
def mode_for(text):
    t=" ".join(fold(text).split())
    modes=[]
    if re.search(r"\b(?:sha-?256|sum\w* kontroln\w*|skrot\w* kryptograficzn\w*)\b",t):modes.append("hash")
    if re.search(r"\b(?:wymiar\w*|rozdzielczosc\w*|wysokosc\w*|szerokosc\w*)\b",t):modes.append("dimensions")
    if re.search(r"\b(?:struktur\w*|kolumn\w*|naglowk\w*|klucz\w*)\b",t):modes.append("structure")
    if re.search(r"\b(?:metadan\w*|trojkat\w*|material\w*|tekstur\w*|animac\w*)\b",t):modes.append("metadata")
    if re.search(r"\b(?:przester\w*|probk\w*|clipping|rms|glosnosc\w*)\b",t):modes.append("audio")
    if re.search(r"\b(?:rozmiar\w*|wielkosc\w*|ile (?:waz\w*|zajm\w*))\b",t) and not modes:return "clarify"
    return modes[0] if len(modes)==1 else "health" if not modes else "clarify"
def expected_formats(text,targets):
    # Remove literal filenames before inspecting file-type constraints.
    q=PATH.sub(" ",fold(text))
    declared=tuple(ext for ext in HEALTH if re.search(r"(?<![a-z0-9])"+re.escape(ext[1:])+r"(?![a-z0-9])",q))
    return declared or tuple(dict.fromkeys(Path(p).suffix.lower() for p in targets))
def interpret(text):
    if not isinstance(text,str) or not text.strip():return None
    t=" ".join(fold(text).split());ps=paths(text)
    recipe=portable.parse(text)
    if recipe is not None:
        if not recipe:return Goal("hold",(),(),"portable_scope")
        targets,kinds=recipe
        return Goal("paired",targets,tuple(dict.fromkeys(shape.types(targets))),"portable",paired=kinds)
    named=shape.named(text)
    reuse=named[1] if named else shape.tail(text)
    if reuse is not None:
        import measurement_follow067 as existing_follow
        if existing_follow.request(text) is not None:return None
        targets=target_reply(reuse)
        if not named and targets and len(targets)==1:return None
        if not valid_text(text) or not targets or not 2<=len(targets)<=MAX_TARGETS or (named and not named[0]):return Goal("hold",(),(),"reuse_scope")
        return Goal("reuse",targets,tuple(dict.fromkeys(Path(p).suffix.lower() for p in targets)),named[0] if named else "")
    # Explicit routine commands have their own bounded whole-plan validation.
    # A generic/paired goal must not consume them (including rejected plans).
    import project_routines065, portable_routines067
    if project_routines065.request(text) is not None or portable_routines067.request(text) is not None:return None
    # Detect a local multi-artifact goal or a request with unresolved plural
    # targets. Single exact file operations use existing 0.67 tool routes.
    comparison=bool(HASH_CUE.search(t) and COMPARISON_REF.search(t));family=sem.infer(text) if not ps else None
    if (READ_CUE.search(t) or comparison) and INSPECT_CUE.search(t) and any(PRIVATE_PATH.search(fold(p)) for p in ps):return Goal("hold",(),(),"scope")
    import intent_corrections066
    if intent_corrections066.request(text) is not None:return None
    # An explicit bounded batch owns its complete grammar and safety checks.
    import readonly_batch065
    if readonly_batch065.request(text) is not None:return None
    import observation_groups069
    grouped=observation_groups069.interpret(text)
    if grouped is not None:return grouped
    import paired_goal068
    compound=paired_goal068.interpret(text)
    if compound is not None:
        mode,targets,kinds=compound
        if mode=="hold":return Goal("hold",(),(),"paired_scope")
        return Goal("paired",targets,tuple(dict.fromkeys(Path(p).suffix.lower() for p in targets)),paired=kinds)
    if ADVICE.search(t) or not (family or (READ_CUE.search(t) or comparison) and INSPECT_CUE.search(t) and (len(ps)>=2 or comparison and len(ps)==1 or not ps and LOCAL_CUE.search(t) and (PLURAL_CUE.search(t) or AUTO_SCOPE.search(t)))):return None
    if NONREAD.search(t) or re.match(r'^\s*["„«`]',text):return Goal("hold",(),(),"scope")
    if not ps and AUTO_SCOPE.search(t) and AUTO_NONREAD.search(t):return None
    fmts=expected_formats(text,ps)
    if not fmts and family:fmts=(sem.supported(family),)
    if ps and not all(Path(x).suffix.lower() in HEALTH for x in ps):return None
    if not ps and not fmts:return None
    # Existing literal read plans and specialized exact commands own their
    # established semantics; a fallback must not replace their evidence.
    import readonly_batch065, json_schema056, measurement_follow067, project_routines065, portable_routines067, intent_retrieve066, review_propose066, file_hash055
    if file_hash055.request(text) is not None or readonly_batch065.request(text) is not None or json_schema056.request(text) is not None or measurement_follow067.request(text) is not None or project_routines065.request(text) is not None or portable_routines067.request(text) is not None or intent_retrieve066.request(text) is not None or review_propose066.request(text) is not None:return None
    if not family and re.match(r"^(?:sprawdz(?: mi)?|przeanalizuj(?: mi)?) plik\b",t):return None
    clean=NEGATED.sub(" ",t)
    clean=re.sub(r"\bwykonaj (?:lokalne |podstawowe )?(?:sprawdzenie|analize|kontrole)\b","sprawdz",clean)
    if not valid_text(text) or WRITE.search(clean) or EXTERNAL.search(clean) or SECOND_ACTION.search(clean) or family and sem.mixed(clean):return Goal("hold",(),(),"mixed")
    if len(ps)>MAX_TARGETS:return Goal("hold",(),(),"limit")
    if any(not lexical_path(x) for x in ps):return Goal("hold",(),(),"scope")
    if comparison:
        vals=HEX_LITERAL.findall(text)
        if len(ps)!=1 or len(vals)>1:return Goal("hold",(),(),"hash_scope")
        return Goal("hash" if vals else "hash_expected",ps,fmts,expected=vals[0].lower() if vals else None)
    unsupported=bool(RUNTIME.search(t) or UNSUPPORTED_METRIC.search(t) and not HASH_CUE.search(t))
    size=bool(re.search(r"\b(?:rozmiar\w*|wielkosc\w*|ile (?:waz\w*|zajm\w*))\b",t))
    mode="clarify" if unsupported or COMPARE.search(t) else mode_for(t)
    reason="unsupported" if unsupported else "size" if mode=="clarify" and size and not COMPARE.search(t) else ""
    if reason=="size" and set(fmts)=={".png"}:mode="dimensions";reason=""
    return Goal(mode,ps,fmts,reason)
def kinds_for(mode,path):
    ext=Path(path).suffix.lower()
    if ext not in HEALTH:return ()
    if mode=="health":return HEALTH[ext]
    if mode=="hash":return ("hash",)
    if mode=="dimensions":return ({"png":"png","glb":"glb"}.get(ext[1:]),) if ext in (".png",".glb") else ()
    if mode=="structure":return HEALTH[ext] if ext in (".csv",".json") else ()
    if mode=="audio":return ("wav",) if ext==".wav" else ()
    if mode=="metadata":return ("glbmeta",) if ext==".glb" else HEALTH[ext]
    return ()

def candidates(goal,targets):
    if not targets or len(targets)>MAX_TARGETS or any(not lexical_path(p) for p in targets):return None
    if goal.formats and any(Path(p).suffix.lower() not in goal.formats for p in targets):return None
    # If requested formats were explicit but files missing, all requested
    # formats must be represented before executing.
    if not goal.targets and goal.formats and set(Path(p).suffix.lower() for p in targets)!=set(goal.formats):return None
    if goal.mode=="paired":
        import paired_goal068
        if tuple(targets)!=goal.targets or len(goal.paired)!=len(targets) or goal.expected or any(not paired_goal068.compatible(k,p) for k,p in zip(goal.paired,targets)):return None
        return list(zip(goal.paired,targets)) if len(set(goal.paired))>=2 and len(set(zip(goal.paired,targets)))==len(targets) else None
    out=[]
    for p in targets:
        kinds=kinds_for(goal.mode,p)
        if not kinds:return None
        out.extend((k,p) for k in kinds)
    return out if len(out)<=MAX_STEPS else None

def validate_advisory(typed,goal,targets):
    """Model proposal is not authority. Exact permitted tool set/path only.

    Useful for plugging in a future empirically gated semantic interpreter.
    An unvalidated suggestion cannot change scope, order, operation or args.
    """
    required=candidates(goal,targets)
    if required is None or not isinstance(typed,list) or len(typed)!=len(required):return None
    given=[]
    for row in typed:
        if not isinstance(row,dict) or set(row)!={"kind","path"} or row["kind"] not in TOOLS or not lexical_path(row["path"]):return None
        given.append((row["kind"],row["path"]))
    return given if given==required else None

def source_text(chat,digest):
    if not isinstance(digest,str) or not re.fullmatch(r"[a-f0-9]{64}",digest):return None
    for role,content,reset in chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40").fetchall():
        if reset:break
        if role=="user" and sha(content)==digest:return content
    return None

def target_reply(text):
    if not valid_text(text):return None
    ps=paths(text)
    rest=" ".join(fold(PATH.sub(" ",text)).split()).strip(" .!?")
    rest=re.sub(r"[,;:!?]+"," ",rest)
    # Accept only references, ordinary connective/filler words, not hidden actions.
    if not ps or len(ps)>MAX_TARGETS or any(not lexical_path(x) for x in ps):return None
    if re.sub(r"\b(?:te|ten|to|dwa|trzy|cztery|piec|szesc|pliki|plik|prosze|i|oraz|a|chodzi|o|jest|wlasnie|nazwa|nazwy|sa|mam|podaje|podam|wiec|w|z|dla|sprawdz|sprawdzic|sprawdzmy|najpierw)\b"," ",rest).strip():return None
    return ps

def metric_reply(text):
    if not valid_text(text) or paths(text) or WRITE.search(fold(text)) or EXTERNAL.search(fold(text)) or ADVICE.search(fold(text)) or NONREAD.search(fold(text)) or COMPARE.search(fold(text)) or re.search(r'[„”"«»`]',text):return None
    # Capability slot selection only, not a new unrelated long query.
    if len(text)>120:return None
    m=mode_for(text)
    if m=="clarify":return None
    if m=="health" and not re.search(r"\b(?:poprawn\w*|podstawow\w*|kontrol\w*|sprawdz\w* (?:wszystkie|pliki)|czy sa poprawne)\b",fold(text)):return None
    return m

def anchor_for(chat,src,phase,**fields):
    # project_read marker prevents reports being passed as free model instructions.
    return {"kind":"project_read","project":chat.project_key(),"goal_flow068":True,"source068":src,"phase068":phase,**fields}

AUTO_FIELD="auto_targets068"
FAMILY_OPTIONS="family_options068"
FAMILY_CHOICE="family_choice_source068"
AUTO_SCOPE=re.compile(r"\b(?:w (?:tym |wybranym |biezacym )(?:projekcie|folderze)|z (?:tego |wybranego |biezacego )(?:projektu|folderu))\b")
# Explicit current project is not itself authorization for a conceptual or
# hypothetical question. Require file-target evidence or a concrete metric.
AUTO_NONREAD=re.compile(r"\b(?:czy moge|czy mam|czy warto|czy potrafi\w*|czy umiem|nadaj\w*|obslug\w*|wyglad\w*|naturaln\w*|w przyszlosci|kiedys|hipotetycz\w*|teoretycz\w*|gdybym|gdybys|jeslibym|jak uzyc|co to znaczy)\b")
AUTO_OBSERVABLE=re.compile(r"\b(?:plik\w*|wymiar\w*|rozdzielczosc\w*|sha-?256|sum\w* kontroln\w*|struktur\w*|metadan\w*|przester\w*|probk\w*)\b")

def auto_scope(raw,goal):
    return bool(raw and goal and not goal.targets and goal.formats and AUTO_SCOPE.search(fold(raw)) and (AUTO_OBSERVABLE.search(fold(raw)) or sem.infer(raw)) and not AUTO_NONREAD.search(fold(raw)) and not re.search(r"\b(?:podfolder\w*|podkatalog\w*|w przyszlosci|kiedys|hipotetycz\w*|teoretycz\w*|gdybym|gdybys|jeslibym|dwa|dwie|trzy|cztery|piec|szesc|kilka|paru|[2-9])\b",fold(raw)))
AUTO_PRIVATE=re.compile(r"(?:hasl[oa]|kody[ _-]*dostepowe|dane[ _-]*dostepowe|prywatn[ye][ _-]*klucz|klucz[ey]?[ _-]*api|api[ _-]*key|access[ _-]*key|credential|token|password|secret)")
def auto_lexical(p):
    # Metadata is untrusted. Do not select path names with control chars,
    # shell/markup delimiters, unsupported glyphs or trailing dot/space.
    return lexical_path(p) and not AUTO_PRIVATE.search(fold(p)) and all(re.fullmatch(r"[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ .-]+",part) and part==part.strip() and not part.endswith(".") for part in p.split("/"))
def auto_targets_valid(value,goal):
    return isinstance(value,(list,tuple)) and 1<=len(value)<=MAX_TARGETS and all(auto_lexical(p) for p in value) and len({Path(p).suffix.lower() for p in value})==len(value) and set(Path(p).suffix.lower() for p in value)==set(goal.formats)
def unique_types(chat,formats,cancelled=lambda:False):
    """Metadata only. No path is chosen from incomplete inventory."""
    root=chat.s.w.root;found={ext:[] for ext in formats};dirs=entries=0;limited=False;errors=[]
    try:
        if cancelled():return None
        for base,folders,names in os.walk(root,followlinks=False,onerror=errors.append):
            if cancelled():return None
            dirs+=1
            if dirs>250:limited=True;break
            depth=len(Path(base).relative_to(root).parts);keep=[]
            for name in sorted(folders):
                if cancelled():return None
                entries+=1
                if entries>2000:limited=True;break
                if not clean_part(name):continue
                rel=(Path(base)/name).relative_to(root).as_posix()
                if AUTO_PRIVATE.search(fold(rel)):continue
                try:safe_path(root,rel,must_exist=False)
                except (ValueError,OSError):continue
                if (Path(base)/name).is_symlink():continue
                if depth>=4:limited=True;continue
                keep.append(name)
            folders[:]=keep
            for name in sorted(names):
                if cancelled():return None
                entries+=1
                if entries>2000:limited=True;break
                ext=Path(name).suffix.lower()
                if ext not in found:continue
                rel=(Path(base)/name).relative_to(root).as_posix()
                if not auto_lexical(rel):continue
                try:
                    p=safe_path(root,rel)
                    if not p.is_file() or p.is_symlink():continue
                except (ValueError,OSError):continue
                found[ext].append(rel)
                if len(found[ext])>1:return None
            if entries>2000:break
    except (ValueError,OSError,TypeError):return None
    if limited or errors or any(len(items)!=1 for items in found.values()):return None
    return tuple(found[ext][0] for ext in formats)
def auto_inventory(chat,formats):
    import research_stop059
    with research_stop059.local_goal_window068() as cancelled:
        result=unique_types(chat,formats,cancelled)
        if cancelled():raise InterruptedError("Metadata scope cancelled")
        return result
def metric_options(goal,targets):
    """Deterministic feasible outcome choices for an unresolved measurement."""
    targets=goal.targets # stable option numbering across later target discovery/restore
    exts=set(Path(p).suffix.lower() for p in targets) if targets else set(goal.formats)
    if not exts or not exts<=set(HEALTH) or goal.reason=="unsupported":return []
    labels=[]
    if exts=={".glb"}:labels=[("dimensions","wymiary lokalnych siatek"),("metadata","metadane GLB: trójkąty, materiały i animacje")]
    elif exts=={".png"}:labels=[("dimensions","rozdzielczość PNG i szacowana pamięć RGBA8")]
    elif exts=={".wav"}:labels=[("audio","czas, parametry PCM i próbki na granicy zakresu")]
    elif exts=={".csv"}:labels=[("structure","struktura tabeli: kolumny, wiersze i separator")]
    elif exts=={".json"}:labels=[("structure","składnia i powtarzające się klucze JSON")]
    elif exts=={".zip"}:labels=[("health","katalog ZIP bez rozpakowania")]
    else:
        labels=[("health","podstawowa kontrola każdego formatu (nie test działania)")]
        if exts<={".png",".glb"}:labels.append(("dimensions","wymiary obrazów i lokalnych siatek"))
    if goal.reason=="size":
        if exts<= {".glb",".png"}:
            labels=[("dimensions","wymiary obrazów i lokalnych siatek"),("metadata","rozmiar zapisanych plików i podstawowe metadane")] if exts!={".glb"} else [("dimensions","wymiary lokalnych siatek"),("metadata","rozmiar zapisanych plików i metadane GLB")]
        else:return []
    else:labels.append(("hash","obliczenie SHA-256 każdego pliku (bez porównania)"))
    return [(m,l) for m,l in labels if not targets or candidates(Goal(m,goal.targets,goal.formats),targets) is not None]

def metric_choice(text,goal,targets):
    opts=metric_options(goal,targets)
    if pref.correction_like(text):
        mode=pref.contrast(text)
        return mode if goal.reason=="size" and mode in {x[0] for x in opts} and len(opts)==2 and valid_text(text) else None
    t=" ".join(fold(text).split()).rstrip(" .!?") if isinstance(text,str) else ""
    num=re.fullmatch(r"(?:wybieram |wybierz )?([1-3])",t)
    if num:return opts[int(num[1])-1][0] if int(num[1])<=len(opts) else None
    m=metric_reply(text)
    return m if m in {x[0] for x in opts} else None

def exact_expected(text):
    if not isinstance(text,str):return None
    m=re.fullmatch(r"(?:oczekiwana(?: suma)?[: ]+)?([a-fA-F0-9]{64})[.!?]?",text.strip())
    return m[1].lower() if m else None

def restore(chat,a):
    if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("goal_flow068") is not True or a.get("project")!=chat.project_key():return None
    raw=source_text(chat,a.get("source068"));g=interpret(raw)
    if not g or g.mode=="hold":return None
    if g.reason=="portable":
        if any(k in a for k in ("reuse_record068","metric_source068","target_source068",AUTO_FIELD,FAMILY_OPTIONS,FAMILY_CHOICE,"overrides068",revision.KEY)):return None
        if portable.KEY in a:
            if shape.norm(source_text(chat,a[portable.KEY])) not in shape.ACCEPT:return None
        elif a.get("phase068")!="portable_confirm":return None
        return g,g.targets
    if portable.KEY in a:return None
    if g.mode=="reuse":
        if a.get("reuse_name069","")!=g.reason:return None
        record=shape.row_for(chat,g.targets,g.reason or None)
        if not record or shape.fingerprint(record)!=a.get("reuse_record068"):return None
        learned=shape.goal_for(record,g.targets)
        if learned is None:return None
        approved=a.get("reuse_confirm068")
        if approved:
            if shape.norm(source_text(chat,approved)) not in shape.ACCEPT:return None
            return learned,g.targets
        return g,g.targets
    metric=a.get("metric_source068")
    family=sem.infer(raw);family_options=a.get(FAMILY_OPTIONS)
    if family_options is not None and not sem.valid_choices(family,family_options):return None
    if FAMILY_CHOICE in a and family_options is None:return None
    target_hash=a.get("target_source068")
    if target_hash:
        if AUTO_FIELD in a or family_options is not None:return None
        targets=target_reply(source_text(chat,target_hash))
        if g.targets or targets is None:return None
    elif AUTO_FIELD in a:
        if g.targets or not auto_scope(raw,g) or not auto_targets_valid(a[AUTO_FIELD],g):return None
        targets=tuple(a[AUTO_FIELD])
        if family:
            if family_options is None:return None
            answer=source_text(chat,a.get(FAMILY_CHOICE)) if FAMILY_CHOICE in a else None
            index=family_selection(answer) if answer else 1 if len(family_options)==1 else None
            if index is None or not 1<=index<=len(family_options) or targets!=(family_options[index-1],):return None
    else:targets=g.targets
    if metric:
        reply=source_text(chat,metric)
        if g.mode=="hash_expected":
            expected=exact_expected(reply)
            if expected is None:return None
            g=Goal("hash",g.targets,g.formats,expected=expected)
        else:
            mode=metric_choice(reply,g,targets)
            if mode is None:return None
            g=Goal(mode,g.targets,g.formats)
    return g,targets

def family_selection(text):
    if not isinstance(text,str):return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if re.fullmatch(r"[1-9]|10",t):return int(t)
    return selection.request(text)

def ask(chat,src,goal,targets,fields):
    if goal.reason=="portable" and portable.KEY not in fields:
        spec=candidates(goal,targets)
        if not spec:return chat.result(HOLD)
        return chat.result("Kod sposobu nie jest dowodem wcześniejszego wykonania. Sprawdzę lokalnie: "+"; ".join(f"{i}. {path} — {LABELS[k]}" for i,(k,path) in enumerate(spec,1))+". Wykonać tę kontrolę? Niczego jeszcze nie odczytałem.",anchor=anchor_for(chat,src,"portable_confirm",**fields))
    if goal.mode=="reuse":
        record=shape.row_for(chat,targets,goal.reason or None)
        learned=shape.goal_for(record,targets) if record else None
        spec=candidates(learned,targets) if learned else None
        if not record or not spec or shape.roles(spec,targets)!=record["steps"]:return chat.result("Nie mam sprawdzonego sposobu dla tej kolejności typów plików w tym projekcie. Niczego jeszcze nie odczytałem.")
        fields={**fields,"reuse_record068":shape.fingerprint(record)}
        if goal.reason:fields["reuse_name069"]=goal.reason
        msg="Proponuję sprawdzony wcześniej sposób"+(" „"+goal.reason+"”" if goal.reason else "")+" dla nowych plików: "+"; ".join(f"{i}. {path} — {LABELS[k]}" for i,(k,path) in enumerate(spec,1))+". Wykonać tę samą kontrolę? Niczego jeszcze nie odczytałem."
        return chat.result(msg,anchor=anchor_for(chat,src,"reuse_confirm",**fields))
    if goal.mode=="hash_expected":
        return chat.result("Do porównania SHA-256 pliku "+targets[0]+" potrzebuję oczekiwanej sumy (64 znaki szesnastkowe). Podaj ją; niczego jeszcze nie odczytałem.",anchor=anchor_for(chat,src,"hash_expected",**fields))
    if goal.mode=="clarify":
        opts=metric_options(goal,targets)
        if len(opts)<2:return chat.result("Nie mam potwierdzonego pomiaru tego celu w całym zakresie. Jaki konkretny lokalny parametr plików mam sprawdzić? Niczego jeszcze nie odczytałem.")
        return chat.result("Który wynik chcesz otrzymać? "+"; ".join(f"{i}. {label}" for i,(_,label) in enumerate(opts,1))+". Niczego jeszcze nie odczytałem."+(pref.advice(chat,goal.formats,[m for m,_ in opts]) if goal.reason=="size" else ""),anchor=anchor_for(chat,src,"metric",**fields))
    if not targets:
        types=", ".join(x[1:].upper() for x in goal.formats)
        return chat.result("Rozumiem cel: "+MODES[goal.mode]+(". Typy: "+types if types else "")+". Podaj nazwy plików z bieżącego projektu (maks. sześć), np. „Dane.csv i Config.json”. Nie musisz formułować każdego polecenia osobno; po podaniu nazw sprawdzę je lokalnie.",anchor=anchor_for(chat,src,"targets",**fields))
    return None

def locate(chat,path):
    try:
        safe_path(chat.s.w.root,path)
        return path,None
    except (ValueError,OSError):
        # Safe metadata-only recovery for a bare name. Never guess a
        # different directory from an explicit nested path.
        if "/" in path:return None,None
        try:
            _,one,choices=health.inventory(chat,path)
            if one:safe_path(chat.s.w.root,one);return one,None
            return None,choices
        except (ValueError,OSError,TypeError):return None,None

def preflight(chat,goal,targets,overrides,exact=False):
    spec=candidates(goal,targets)
    if spec is None:return None,("metric",None,None)
    resolved={}
    for requested in targets:
        if requested in resolved:continue
        # Override must come from exact prior user clarification, validated
        # by caller. Never treat a stored model-generated path as authority.
        path=overrides.get(requested,requested)
        if not lexical_path(path) or Path(path).suffix.lower()!=Path(requested).suffix.lower():return None,("resolve",requested,None)
        if exact:
            if path!=requested:return None,("resolve",requested,None)
            try:safe_path(chat.s.w.root,path);current,choices=path,None
            except (ValueError,OSError):return None,("resolve",requested,None)
        else:current,choices=locate(chat,path)
        if current is None:return None,("resolve",requested,choices)
        resolved[requested]=current
    return [Step(k,p,resolved[p],goal.expected if k=="hash" else None) for k,p in spec],None

def verified_report(raw,kind,path):
    if not isinstance(raw,str) or not raw.strip() or len(raw)>1000 or FAIL in raw:return "failed",FAIL
    # An adapter may return bounded diagnostic text instead of raising. Bind
    # accepted evidence to the exact kind and path; do not mark a malformed
    # JSON parse or zero/partial GLB dimension measurement as complete.
    starts={"csvstructure":"CSV: separator ","png":"PNG: ","wav":"WAV PCM 16-bit: ","zip":"ZIP: ","glbmeta":"GLB 2.0: ","hash":"SHA-256 ("}
    if kind=="json":ok=bool(re.match(re.escape(path)+r": Powtórzone klucze w tych samych obiektach JSON: [0-9]+[.]",raw))
    elif kind=="glb":
        match=re.match(r"GLB: potwierdzone wymiary prymitywów ([0-9]+), niepotwierdzone ([0-9]+),",raw)
        ok=bool(match and int(match[1])>0 and int(match[2])==0)
    else:ok=kind in starts and raw.startswith(starts[kind])
    if not ok:return "inconclusive",raw
    return "returned",raw

def verified_expected(step,report):
    expected=step.get("args",{}).get("expected")
    if expected is None:return True
    m=re.match(r"^SHA-256 \([0-9]+ B\): ([a-f0-9]{64})\n",report)
    return bool(m and ("\nZgodna z podaną sumą." if m[1]==expected else "\nNIEZGODNA z podaną sumą.") in report)

def typed_plan(chat,src,steps):
    return contract.build(src,chat.project_key(),[{"id":"s"+str(i),"tool":step.kind,"args":{"path":step.path,"requested":step.requested,**({"expected":step.expected} if step.expected else {})},"effect":"local_read"} for i,step in enumerate(steps,1)],network="none",max_steps=MAX_STEPS)

def scope_record(chat,src,plan,fields):
    value={"kind":"project_read","project":chat.project_key(),"goal_flow068":True,"source068":src,"plan_sha068":plan["plan_sha"],**fields}
    raw=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    if len(raw.encode())>16000:raise ValueError("Goal scope too large")
    with chat.db:chat.db.execute("INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)",(SCOPE_KEY,raw))
    return value

def stored_scope(chat):
    row=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(SCOPE_KEY,)).fetchone()
    if not row or not isinstance(row[0],str) or len(row[0].encode())>16000:return None
    try:a=json.loads(row[0]);return a if isinstance(a,dict) and set(a)<= {"kind","project","goal_flow068","source068","plan_sha068","metric_source068","target_source068","overrides068",AUTO_FIELD,FAMILY_OPTIONS,FAMILY_CHOICE,"reuse_record068","reuse_confirm068","reuse_name069",portable.KEY,revision.KEY} else None
    except (ValueError,TypeError,RecursionError):return None

def execute(chat,src,steps,fields,progress=None,resume=False,refresh=None):
    plan=typed_plan(chat,src,steps);store=ChatStore(chat)
    try:old=lifecycle.load(store)
    except (ValueError,TypeError,KeyError,OSError):return chat.result(RETRY)
    if refresh is not None:
        previous_anchor,scope,old_raw,old_scope_raw,old_reports=refresh
        if old is None or old["phase"]!="done" or old.get("plan_sha")!=plan["plan_sha"] or stored_scope(chat)!=scope or store.load()!=old_raw:return chat.result(recheck.HOLD)
        durable=store;store=recheck.Temporary()
    elif resume:
        scope=stored_scope(chat)
        if old is None or not scope or scope.get("plan_sha068")!=plan["plan_sha"]:return chat.result(RETRY)
    else:
        if old is not None and old["phase"]!="done":return chat.result(BUSY)
        try:scope=scope_record(chat,src,plan,fields)
        except (ValueError,OSError):return chat.result(RETRY)
    completed_replay=resume and old is not None and old["phase"]=="done"
    expected={d["id"]:(d,step) for d,step in zip(plan["steps"],steps)}
    observed={}
    def adapter(d):
        spec,step=expected[d["id"]]
        if spec!=d or chat.project_key()!=plan["project"]:raise ValueError("Scope changed")
        if refresh is not None and (stored_scope(chat)!=scope or durable.load()!=old_raw):raise ValueError("Refresh scope changed")
        safe_path(chat.s.w.root,step.path)
        raw=legacy_plan.step_report(chat,("",[(step.kind,step.slots)],None))
        outcome,text=verified_report(raw,step.kind,step.path)
        if sensitive(text) or scrub(text)!=text:outcome,text="inconclusive","Nie potwierdziłem bezpiecznego ograniczonego raportu."
        result=contract.step_result(d,"verified" if outcome=="returned" else outcome,{"report_sha":contract.digest(text),"step_sha":contract.digest(spec),"scope":"bounded_tool_report"},text)
        observed[d["id"]]=result
        return result
    def verify_saved(d,result):
        return chat.project_key()==plan["project"] and verified_report(result["message"],d["tool"],d["args"]["path"])[0]=="returned" and verified_expected(d,result["message"]) and result.get("evidence")=={"report_sha":contract.digest(result["message"]),"step_sha":contract.digest(d),"scope":"bounded_tool_report"} and not sensitive(result["message"]) and scrub(result["message"])==result["message"]
    def verify(d,result):return observed.get(d["id"])==result and verify_saved(d,result)
    def update(i,n):
        if progress:progress(f"Sprawdzam krok {i}/{n}: {LABELS[steps[i-1].kind]} — {steps[i-1].path}")
    try:
        import research_stop059
        if completed_replay:
            # No fresh tool or progress window for inspecting a completed run.
            state=lifecycle.run(plan,store,adapter,verify,validate_plan=contract.valid_plan,validate_result=contract.valid_result,verify_saved=verify_saved,resume=True)
        else:
            with research_stop059.local_goal_window068() as cancelled:
                state=lifecycle.run(plan,store,adapter,verify,validate_plan=contract.valid_plan,validate_result=contract.valid_result,verify_saved=verify_saved,resume=resume,progress=update,cancelled=cancelled)
    except (ValueError,OSError,TypeError,KeyError):return chat.result(recheck.HOLD,anchor=previous_anchor) if refresh is not None else chat.result(RETRY)
    if refresh is not None:
        if state["phase"]!="done" or state["next"]!=len(steps) or cancelled():return chat.result(recheck.HOLD,anchor=previous_anchor if stored_scope(chat)==scope and durable.load()==old_raw else None)
        if chat.project_key()!=plan["project"] or stored_scope(chat)!=scope or durable.load()!=old_raw or saved_evidence(chat,previous_anchor)!=(steps,old_reports):return chat.result(recheck.HOLD)
        # CAS old checkpoint and exact saved scope in the existing single DB
        # transaction. No stale refresh can replace a different completed goal.
        try:
            with chat.db:
                if stored_scope(chat)!=scope or chat.project_key()!=plan["project"]:return chat.result(recheck.HOLD)
                row=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=? AND EXISTS(SELECT 1 FROM chat_options WHERE name=? AND value=?)",(store.load(),lifecycle.KEY,old_raw,SCOPE_KEY,old_scope_raw))
                if row.rowcount!=1:return chat.result(recheck.HOLD)
        except (ValueError,OSError,TypeError,KeyError):return chat.result(recheck.HOLD)
        return chat.result(recheck.comparison(steps,old_reports,[item["result"]["message"] for item in state["reports"]],LABELS),anchor=previous_anchor)
    reports=[]
    for i,item in enumerate(state["reports"],1):
        step=steps[i-1];message=item["result"]["message"]
        reports.append(f"{i}. {step.path} — {LABELS[step.kind]} [odczyt]:\n{message}")
    good=state["next"];total=len(steps)
    heading="Odzyskałem zapisane wyniki lokalnego planu" if completed_replay else "Wznowiłem tylko niepotwierdzony i pozostałe kroki" if resume else "Wykonałem lokalny plan"
    summary=f"{heading}: {good}/{total} ma odczyt narzędzia; {total-good} niepotwierdzonych."
    if FAMILY_OPTIONS in fields:summary+=" Zakres ustaliłem na podstawie rzeczywistych metadanych wybranego projektu"+(" i wybranej przez Ciebie opcji." if FAMILY_CHOICE in fields else ".")
    elif AUTO_FIELD in fields:summary+=" Wybrałem po jednym pliku każdego wskazanego typu na podstawie metadanych wybranego projektu."
    tail="\nTo zapisane wyniki z czasu wcześniejszego odczytu. Nie powtarzałem żadnego kroku." if completed_replay else ""
    if state["phase"]!="done":
        if good<total:
            attempted=observed.get(plan["steps"][good]["id"])
            if attempted and attempted["status"]!="verified":reports.append(f"{good+1}. {steps[good].path} [niepotwierdzony]:\n"+attempted["message"])
        tail="\nZatrzymałem plan przy niepotwierdzonym kroku lub limicie etapu. Po poprawieniu dostępności możesz napisać „Wznów plan”; zachowane wyniki nie będą powtarzane." if state["reason"]!="attempt_limit" else "\nOsiągnięto limit prób tego planu. Możesz go odrzucić i rozpocząć nowy."
    # Learn only from actual completed reads plus an explicit corrective contrast
    # to the immediately preceding unresolved size goal (never a numbered choice).
    if revision.KEY in fields:
        r=fields[revision.KEY]
        tail+=f"\nZachowane wyniki pierwszych {r['prefix']} kroków dotyczą wcześniejszego odczytu. Zmieniony niepotwierdzony plik: {r['old']} → {r['new']}. Nie powtarzałem potwierdzonej części."
    if state["phase"]=="done" and good==total and not completed_replay:
        original=interpret(source_text(chat,src))
        correction=source_text(chat,fields.get("metric_source068"))
        mode=pref.contrast(correction)
        if original and original.reason=="size" and original.targets and mode and metric_choice(correction,original,original.targets)==mode and all(step.kind in kinds_for(mode,step.path) for step in steps):
            try:
                raw=pref.remember(pref.load(chat),chat.project_key(),original.formats,mode,pref.now())
                if raw:
                    pref.save(chat,raw);tail+="\nZapamiętałem ten wybór pomiaru dla tego projektu. Przy podobnym celu zaproponuję go, ale poczekam na Twój wybór. Możesz napisać „Zapomnij wybór pomiaru”."
            except (ValueError,OSError,TypeError):pass
    return chat.result(summary+"\n"+"\n".join(reports)+"\n"+GAP+tail,anchor={**scope,"phase068":"done" if state["phase"]=="done" else "paused","verified_count068":good,"step_count068":total})

def override_map(chat,a,targets):
    pairs=a.get("overrides068",[])
    if not isinstance(pairs,list) or len(pairs)>MAX_TARGETS:return None
    result={}
    if revision.KEY in a:
        if pairs:return None
        return revision.pair_override(chat,a[revision.KEY],targets)
    for pair in pairs:
        if not isinstance(pair,dict) or set(pair)!={"target","source","path","choices"}:return None
        requested=pair["target"];path=pair["path"];raw=source_text(chat,pair["source"])
        if requested not in targets or requested in result or not lexical_path(path) or Path(path).suffix.lower()!=Path(requested).suffix.lower() or raw is None:return None
        reply=target_reply(raw)
        if reply==(path,):result[requested]=path;continue
        index=selection.request(raw);choices=pair["choices"]
        if index is None and raw.strip().isdigit():index=int(raw.strip())
        if not isinstance(choices,list) or not isinstance(index,int) or not 1<=index<=len(choices)<=10 or choices[index-1]!=path:return None
        # Revalidate the actual choice path and source name. Former directory
        # listing is not trusted as code and selected file must still exist.
        if Path(path).name.casefold()!=Path(requested).name.casefold():return None
        result[requested]=path
    return result

def run_goal(chat,src,goal,targets,fields,progress,resume=False):
    if not targets and goal.mode not in ("clarify","hash_expected") and auto_scope(source_text(chat,src),goal):
        family=sem.infer(source_text(chat,src))
        try:
            if family:
                options=sem.scan(chat,family)
                if options is None:return chat.result("Nie potwierdziłem kompletnej, bezpiecznej listy plików w tym zakresie. Podaj dokładną nazwę lub zawęź folder; niczego jeszcze nie odczytałem.",anchor=anchor_for(chat,src,"targets",**fields))
                if not options:return chat.result("Nie znalazłem dostępnych plików tego rodzaju w wybranym zakresie. Nie odczytałem żadnego pliku.",anchor=anchor_for(chat,src,"targets",**fields))
                if not any(Path(path).suffix.lower()==sem.supported(family) for path in options):return chat.result("Znalazłem pliki tego rodzaju, ale żaden format nie ma potwierdzonego lokalnego pomiaru. Nie odczytałem treści.",anchor=anchor_for(chat,src,"targets",**fields))
                if len(options)>1:
                    labels=[f"{i}. {path} — {sem.label(family,path)}" for i,path in enumerate(options,1)]
                    return chat.result("Znalazłem kilka plików pasujących do opisu. Który sprawdzić? "+"; ".join(labels)+". Niczego jeszcze nie odczytałem.",anchor=anchor_for(chat,src,"family",**{**fields,FAMILY_OPTIONS:options}))
                if Path(options[0]).suffix.lower()!=sem.supported(family):return chat.result("Znalazłem "+options[0]+", ale dostępne lokalne narzędzie nie obsługuje tego formatu. Nie odczytałem treści.")
                exact=tuple(options);fields={**fields,FAMILY_OPTIONS:options}
            else:exact=auto_inventory(chat,goal.formats)
        except InterruptedError:return chat.result("Przerwałem przegląd metadanych folderu. Niczego jeszcze nie odczytałem.",anchor=anchor_for(chat,src,"targets",**fields))
        if exact:
            if candidates(goal,exact) is None:return chat.result("Znalazłem pliki, ale nie potwierdziłem pomiaru wszystkich typów w limicie sześciu kroków. Wskaż mniejszy zakres lub inny pomiar; niczego jeszcze nie odczytałem.")
            targets=exact;fields={**fields,AUTO_FIELD:list(exact)}
        else:return chat.result("Nie znalazłem jednoznacznego, bezpiecznego zestawu po jednym pliku każdego wskazanego typu w wybranym projekcie. Podaj dokładne nazwy plików; niczego jeszcze nie odczytałem.",anchor=anchor_for(chat,src,"targets",**fields))
    question=ask(chat,src,goal,targets,fields)
    if question is not None:return question
    if goal.reason=="portable":
        if targets!=goal.targets or interpret(source_text(chat,src))!=goal or shape.norm(source_text(chat,fields.get(portable.KEY))) not in shape.ACCEPT:return chat.result(HOLD)
    overrides=override_map(chat,fields,targets)
    if overrides is None:return chat.result(HOLD)
    steps,problem=preflight(chat,goal,targets,overrides,exact=AUTO_FIELD in fields or goal.reason=="portable")
    if problem:
        if goal.reason=="portable":return chat.result("Nie potwierdziłem wszystkich dokładnie wskazanych nowych plików. Powtórz kod z poprawnymi ścieżkami. Niczego jeszcze nie odczytałem.")
        if AUTO_FIELD in fields:return chat.result(RETRY)
        if problem[0]=="metric":
            return chat.result("Nie potwierdziłem zgodności wybranego pomiaru ze wszystkimi plikami. Podaj nowy, mniejszy zakres lub inny konkretny parametr. Nie odczytałem żadnego pliku.")
        _,requested,choices=problem
        if choices:
            answer="Nie zgaduję pliku "+requested+". Wybierz właściwy numer: "+ "; ".join(f"{i}. {p}" for i,p in enumerate(choices,1))+". Pozostałe kroki planu czekają."
        else:answer="Nie znalazłem dostępnego pliku "+requested+". Podaj właściwą ścieżkę tego pliku w projekcie. Pozostałe kroki planu czekają."
        return chat.result(answer,anchor=anchor_for(chat,src,"resolve",need068=requested,choices068=choices or [],**fields))
    if "reuse_record068" in fields:
        record=shape.row_for(chat,targets,fields.get("reuse_name069"))
        if not record or shape.fingerprint(record)!=fields.get("reuse_record068") or shape.goal_for(record,targets)!=goal or shape.norm(source_text(chat,fields.get("reuse_confirm068"))) not in shape.ACCEPT:return chat.result("Nie potwierdziłem aktualnego zapamiętanego sposobu. Niczego jeszcze nie odczytałem.")
    if goal.reason=="portable" and (interpret(source_text(chat,src))!=goal or shape.norm(source_text(chat,fields.get(portable.KEY))) not in shape.ACCEPT):return chat.result(HOLD)
    return execute(chat,src,steps,fields,progress,resume)

def start_if_goal(chat,text,progress):
    # Existing typed explicit plan has stronger semantics than this fallback;
    # never override a known recipe with a generic default.
    new=interpret(text)
    legacy_error=None
    try:
        existing=legacy_plan.request(text)
        if existing is not None:
            if not new or not (new.mode=="paired" or new.mode=="hold" and new.reason in ("paired_scope","grouped_scope","grouped_limit")):return None
            # A recognized shared-artifact scope is complete only through its
            # strict binder. A permissive old matcher might omit an unsupported
            # second observation or reverse requested order.
            prepared,legacy_error=legacy_plan.prepare(existing)
            if new.reason not in ("grouped_observations","grouped_scope","grouped_limit"):
                if prepared is not None and legacy_error is None:return None
    except (ValueError,TypeError,ArithmeticError,RecursionError):pass
    import config_key_goal068
    if new is None:
        if config_key_goal068.semantic_mixed(text):
            chat.add("user",text if valid_text(text) else "[Pominięto prywatny cel]")
            return chat.result(MIXED)
        return None
    if new.mode!="hold" or new.reason=="mixed":
        if config_key_goal068.semantic_authority(text) is not None:
            result=config_key_goal068.request(chat,text,"diagnosis",progress,semantic=True)
            if result is not None:return result
    chat.add("user",text if valid_text(text) else "[Pominięto prywatny cel]")
    if new.mode=="hold":
        import polite_read066
        if new.reason in ("paired_scope","grouped_scope"):
            if polite_read066.normalize(text)[1]:return chat.result(polite_read066.HOLD)
            detail=("\n"+legacy_error) if legacy_error else ""
            return chat.result("Nie potwierdziłem każdego żądanego wyniku osobno. Podaj konkretne parametry tych plików; niczego jeszcze nie odczytałem."+detail)
        return chat.result(MIXED if new.reason=="mixed" else LIMIT if new.reason in ("limit","grouped_limit") else "Podaj jeden plik i oczekiwaną sumę SHA-256 do porównania. Niczego jeszcze nie odczytałem." if new.reason=="hash_scope" else HOLD)
    return run_goal(chat,sha(text),new,new.targets,{},progress)

def resume_existing(chat,text,progress):
    a=stored_scope(chat)
    if a is None:return None
    recovered=restore(chat,a)
    chat.add("user",text)
    if not recovered:return chat.result(RETRY)
    g,targets=recovered;fields={k:a[k] for k in ("metric_source068","target_source068","overrides068",AUTO_FIELD,FAMILY_OPTIONS,FAMILY_CHOICE,"reuse_record068","reuse_confirm068","reuse_name069",portable.KEY,revision.KEY) if k in a}
    if AUTO_FIELD in fields:
        try:
            if FAMILY_OPTIONS in fields:
                current=sem.scan(chat,sem.infer(source_text(chat,a["source068"])))
                if current!=fields[FAMILY_OPTIONS]:return chat.result(RETRY)
                current=targets
            else:current=auto_inventory(chat,g.formats)
        except InterruptedError:return chat.result("Przerwałem ponowne sprawdzenie zakresu. Zapis poprzedniego planu bez zmian.")
        if current!=targets:return chat.result(RETRY)
    overrides=override_map(chat,fields,targets)
    if overrides is None:return chat.result(RETRY)
    if revision.KEY in fields:
        spec=candidates(g,targets)
        if spec is None:return chat.result(RETRY)
        steps=[Step(k,p,overrides.get(p,p),g.expected if k=="hash" else None) for k,p in spec];problem=None
    else:steps,problem=preflight(chat,g,targets,overrides,exact=AUTO_FIELD in fields or g.reason=="portable")
    if problem or typed_plan(chat,a["source068"],steps)["plan_sha"]!=a.get("plan_sha068"):return chat.result(RETRY)
    if "reuse_record068" in fields:
        record=shape.row_for(chat,targets,fields.get("reuse_name069"))
        if not record or shape.fingerprint(record)!=fields.get("reuse_record068") or shape.goal_for(record,targets)!=g:return chat.result(RETRY)
    return execute(chat,a["source068"],steps,fields,progress,resume=True)

def explicit_recovery_action(text):
    t=' '.join(fold(text).split()).rstrip(" .!?")
    if t in ("wznow plan","wznow lokalny plan","ponow nieudane kroki","powtorz niepotwierdzone kroki"):return "resume"
    if t in ("odrzuc lokalny plan","odrzuc przerwany plan"):return "discard"
    from task_status067 import request as is_status
    return "status" if is_status(text) else None

def orphaned_checkpoint_row(chat,scope):
    """Only a latest unanswered exact goal may bind a saved checkpoint.
    No tool invocation or status publication in this predicate.
    """
    if not scope:return None
    try:
        if not restore(chat,scope):return None
    except (ValueError,TypeError,KeyError,OSError):return None
    last=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
    sources={scope[k] for k in ("source068","metric_source068","target_source068",FAMILY_CHOICE,"reuse_confirm068",portable.KEY) if isinstance(scope.get(k),str)}
    rev=scope.get(revision.KEY)
    if isinstance(rev,dict) and isinstance(rev.get("confirm_sha"),str):sources.add(rev["confirm_sha"])
    pairs=scope.get("overrides068",[])
    if not isinstance(pairs,list):return None
    for item in pairs:
        if isinstance(item,dict) and isinstance(item.get("source"),str):sources.add(item["source"])
    if not last or last[0]!="user" or last[2] or not isinstance(last[1],str) or sha(last[1]) not in sources:return None
    answer_sha=sha(last[1])
    if answer_sha!=scope.get("source068"):
        # A confirmation/selection digest alone is not unique. Require the
        # immediately preceding exact current goal's typed proposal/context.
        from conversation_failure070 import orphan_preceding_anchor
        before=orphan_preceding_anchor(chat)
        if not isinstance(before,dict) or before.get("goal_flow068") is not True or before.get("project")!=chat.project_key() or before.get("source068")!=scope.get("source068"):return None
        if isinstance(rev,dict) and answer_sha==rev.get("confirm_sha"):
            candidate=before.get(revision.CANDIDATE)
            if before.get("phase068")!="revision_confirm" or not isinstance(candidate,dict) or any(candidate.get(k)!=rev.get(k) for k in ("old","new","request_sha","prefix")):return None
        else:
            expected=set()
            for k,phases in (("metric_source068",("metric","hash_expected")),("target_source068",("targets",)),(FAMILY_CHOICE,("family",)),("reuse_confirm068",("reuse_confirm",)),(portable.KEY,("portable_confirm",))):
                if answer_sha==scope.get(k):expected.update(phases)
            if any(isinstance(i,dict) and i.get("source")==answer_sha and i.get("target")==before.get("need068") for i in pairs):expected.add("resolve")
            if before.get("phase068") not in expected:return None
    try:row=lifecycle.load(ChatStore(chat))
    except (ValueError,TypeError,KeyError,OSError):return None
    if not row or any(row[k]!=v for k,v in (("goal_sha",scope.get("source068")),("project",chat.project_key()),("plan_sha",scope.get("plan_sha068")))):return None
    return row

def orphaned_checkpoint_status(chat,text,scope):
    if explicit_recovery_action(text)!="status":return None
    row=orphaned_checkpoint_row(chat,scope)
    if not row:return None
    good=row["next"];total=len(row["ids"]);phase="done" if row["phase"]=="done" else "paused"
    answer=f"Odczytałem zapis postępu po przerwaniu poprzedniej sesji: {good}/{total} kroków ma potwierdzony wynik. Nie wykonuję pracy w tle. Napisz „Wznów plan”, aby {'odzyskać zapisany raport' if phase=='done' else 'kontynuować tylko pozostałe kroki'}."
    chat.add("user",text)
    return chat.result(answer,anchor={**scope,"phase068":phase,"verified_count068":good,"step_count068":total})

def learn_shape(chat,a,name=None,replace_named=False):
    try:
        if not isinstance(a,dict) or a.get("phase068")!="done" or a.get("project")!=chat.project_key() or not a.get("goal_flow068"):return chat.result("Nie zapamiętałem sposobu: najpierw zakończ pełną lokalną kontrolę kilku plików.")
        sc=stored_scope(chat)
        if not sc or a.get("plan_sha068")!=sc.get("plan_sha068") or a.get("source068")!=sc.get("source068") or any(k in sc for k in ("reuse_record068",AUTO_FIELD,"overrides068",revision.KEY)):raise ValueError("scope")
        recovered=restore(chat,sc)
        if not recovered:raise ValueError("scope")
        goal,targets=recovered
        if goal.mode not in shape.MODES or not goal.targets or targets!=goal.targets or len(targets)<2:raise ValueError("scope")
        steps,problem=preflight(chat,goal,targets,{},exact=True)
        if problem:raise ValueError("scope")
        plan=typed_plan(chat,sc["source068"],steps);row=lifecycle.load(ChatStore(chat))
        if not row or row["phase"]!="done" or row["plan_sha"]!=plan["plan_sha"] or row["plan_sha"]!=sc["plan_sha068"] or row["goal_sha"]!=sc["source068"] or row["project"]!=chat.project_key() or len(row["reports"])!=len(steps):raise ValueError("checkpoint")
        for d,item in zip(plan["steps"],row["reports"]):
            result=item["result"];report=result["message"]
            if not contract.valid_result(d,result) or verified_report(report,d["tool"],d["args"]["path"])[0]!="returned" or not verified_expected(d,report) or result["evidence"]!={"report_sha":contract.digest(report),"step_sha":contract.digest(d),"scope":"bounded_tool_report"} or sensitive(report) or scrub(report)!=report:raise ValueError("evidence")
        old_raw=shape.load(chat)
        if replace_named:
            raw=shape.replace_named(old_raw,chat.project_key(),targets,goal.mode,[(step.kind,step.requested) for step in steps],shape.now(),name)
            if raw is None:return chat.result("Nie zastąpiłem sposobu: wymagana jest istniejąca nazwa i ta sama kolejność typów plików.",anchor=a)
            if shape.load(chat)!=old_raw or chat.project_key()!=sc["project"]:raise ValueError("stale")
            if raw==old_raw:return chat.result("Nazwany sposób już ma te same sprawdzone kroki.",anchor=a)
            with chat.db:
                changed=chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(raw,shape.KEY,old_raw)).rowcount
                if changed!=1:raise ValueError("stale")
            return chat.result("Zastąpiłem nazwany sposób „"+name+"” nowymi sprawdzonymi krokami. Pozostałe sposoby bez zmian. Nie zapisuję nazw plików ani wyników.")
        if name and any(r["project"]==chat.project_key() and r.get("name")==name for r in shape.records(shape.load(chat),shape.now())):return chat.result("Ta nazwa jest już zajęta. Wybierz inną; poprzedni sposób pozostał bez zmian.",anchor=a)
        prior=shape.row_for(chat,targets)
        raw=shape.remember(shape.load(chat),chat.project_key(),targets,goal.mode,[(step.kind,step.requested) for step in steps],shape.now(),name)
        if not raw:raise ValueError("shape")
        shape.save(chat,raw)
        if name:return chat.result("Zapamiętałem nazwany sposób „"+name+"”. Podaj nowe pliki: „Sprawdź sposobem "+name+": …”. Nie zapisuję nazw plików ani wyników.")
        return chat.result("Zapamiętałem sprawdzony sposób dla tej kolejności typów plików: "+", ".join(x[1:].upper() for x in shape.types(targets))+". Nie zapisuję nazw ani wyników. Gdy podasz nowe pliki i napiszesz „Sprawdź tak samo”, zaproponuję tę kontrolę; możesz napisać „Zapomnij sposób sprawdzania”."+(" Zastąpiłem wcześniejszy sposób dla tej samej kolejności typów." if prior and (prior.get("mode")!=goal.mode or prior.get("steps")!=shape.roles([(step.kind,step.requested) for step in steps],targets)) else ""))
    except (ValueError,OSError,TypeError,KeyError):return chat.result("Nie zapamiętałem sposobu: nie potwierdziłem kompletnego poprzedniego planu i jego wyników.")

def saved_evidence(chat,a):
    try:
        sc=stored_scope(chat)
        if not sc or not isinstance(a,dict) or a.get("phase068") not in ("paused","done") or any(a.get(k)!=v for k,v in sc.items()) or a.get("project")!=chat.project_key():raise ValueError("scope")
        recovered=restore(chat,sc)
        if not recovered:raise ValueError("scope")
        g,targets=recovered;spec=candidates(g,targets);overrides=override_map(chat,sc,targets)
        if spec is None or overrides is None:raise ValueError("scope")
        steps=[Step(k,p,overrides.get(p,p),g.expected if k=="hash" else None) for k,p in spec]
        plan=typed_plan(chat,sc["source068"],steps);row=lifecycle.load(ChatStore(chat))
        if not row or any(row[k]!=v for k,v in (("plan_sha",plan["plan_sha"]),("goal_sha",sc["source068"]),("project",chat.project_key()))) or sc["plan_sha068"]!=plan["plan_sha"] or row["ids"]!=[d["id"] for d in plan["steps"]]:raise ValueError("checkpoint")
        if row["next"]!=a.get("verified_count068") or len(steps)!=a.get("step_count068") or (row["phase"]=="done")!=(a["phase068"]=="done"):raise ValueError("checkpoint phase")
        reports=[]
        for item,d in zip(row["reports"],plan["steps"]):
            result=item["result"];report=result["message"]
            if not contract.valid_result(d,result) or verified_report(report,d["tool"],d["args"]["path"])[0]!="returned" or not verified_expected(d,report) or result["evidence"]!={"report_sha":contract.digest(report),"step_sha":contract.digest(d),"scope":"bounded_tool_report"} or sensitive(report) or scrub(report)!=report:raise ValueError("evidence")
            reports.append(report)
        return steps,reports
    except (ValueError,TypeError,KeyError,OSError,AttributeError,RecursionError):return None

def explain_previous(chat,a):
    import goal_conclusion068 as conclusion
    evidence=saved_evidence(chat,a)
    return chat.result(conclusion.render(*evidence),anchor=a) if evidence else chat.result(conclusion.HOLD)

def request(chat,text,a,progress=None):
    if not isinstance(text,str):return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    import goal_selective_recheck069 as selective
    if selective.looks(text):
        chat.add("user",text if valid_text(text) else "[Pominięto prywatny zakres]")
        return selective.run(chat,text,a,progress)
    if isinstance(a,dict) and a.get("kind")==selective.KEY:
        import goal_conclusion068 as selective_conclusion
        if selective_conclusion.request(text):
            chat.add("user",text);e=selective.evidence(chat,a)
            return chat.result(("Wnioski z ostatniej wybranej kontroli:\n"+selective_conclusion.render(*e).replace("Możesz wznowić plan.","Możesz ponownie zlecić wybrane pomiary.")) if e else selective.HOLD,anchor=a if e else None)
    import goal_acceptance069 as acceptance
    if acceptance.looks(text):
        criteria=acceptance.parse(text) if valid_text(text) else None
        chat.add("user",text if valid_text(text) else "[Pominięto prywatne kryteria]")
        if criteria and isinstance(a,dict) and a.get("kind")==selective.KEY:
            evidence=selective.evidence(chat,a)
            return chat.result(acceptance.render(criteria,*evidence) if evidence else acceptance.HOLD,anchor=a if evidence else None)
        if not criteria or not isinstance(a,dict) or a.get("phase068") not in ("done","paused"):
            return chat.result(acceptance.HOLD,anchor=a)
        evidence=saved_evidence(chat,a)
        return chat.result(acceptance.render(criteria,*evidence) if evidence else acceptance.HOLD,anchor=a if evidence else None)
    if recheck.request(text) and (isinstance(a,dict) and a.get("goal_flow068") or "plan" in t):
        chat.add("user",text);return recheck.fresh(chat,a,progress)
    if t=="zapomnij wybor pomiaru":
        chat.add("user",text)
        try:pref.save(chat,pref.forget(pref.load(chat),chat.project_key(),pref.now()))
        except (ValueError,OSError,TypeError):return chat.result("Nie potwierdziłem usunięcia wyboru pomiaru.")
        return chat.result("Zapomniałem wybory pomiaru dla tego projektu. Nie zmieniłem żadnego pliku.")
    export_name=portable.export_name(text)
    if export_name is not None:
        chat.add("user",text);return chat.result(portable.export(shape.load(chat),chat.project_key(),export_name,shape.now()) if valid_text(text) else HOLD)
    action=shape.name_action(text)
    if action:
        chat.add("user",text);op,name=action
        if not name or not valid_text(text):return chat.result("Nieprawidłowa nazwa sposobu.")
        if op in ("learn","replace"):return learn_shape(chat,a,name,op=="replace")
        if not any(r["project"]==chat.project_key() and r.get("name")==name for r in shape.records(shape.load(chat),shape.now())):return chat.result("Nie mam takiego nazwanego sposobu w tym projekcie.")
        shape.save(chat,shape.forget_named(shape.load(chat),chat.project_key(),name,shape.now()))
        return chat.result("Usunąłem nazwany sposób „"+name+"” z pamięci tego projektu.")
    if t=="pokaz nazwane sposoby sprawdzania":
        chat.add("user",text);return chat.result(shape.listing(shape.load(chat),chat.project_key(),shape.now()))
    if t in shape.LEARN:
        chat.add("user",text);return learn_shape(chat,a)
    if t in shape.FORGET:
        chat.add("user",text)
        try:shape.save(chat,shape.forget(shape.load(chat),chat.project_key(),shape.now()))
        except (ValueError,OSError,TypeError):return chat.result("Nie potwierdziłem usunięcia sposobu sprawdzania.")
        return chat.result("Zapomniałem zapamiętane sposoby sprawdzania w tym projekcie. Nie zmieniłem żadnego pliku.")
    action=explicit_recovery_action(text)
    explicit_resume=action=="resume"
    explicit_discard=action=="discard"
    known=stored_scope(chat)
    if explicit_resume and known:return resume_existing(chat,text,progress)
    if explicit_discard and known:
        chat.add("user",text)
        lifecycle.discard(ChatStore(chat))
        with chat.db:chat.db.execute("DELETE FROM chat_options WHERE name=?",(SCOPE_KEY,))
        return chat.result("Odrzuciłem tylko lokalny zapis planu. Nie zmieniłem żadnego pliku projektu.")
    recovered_status=orphaned_checkpoint_status(chat,text,known)
    if recovered_status is not None:return recovered_status
    if not isinstance(a,dict) or a.get("goal_flow068") is not True:return start_if_goal(chat,text,progress)
    phase=a.get("phase068")
    import wav_trim_follow068 as wav_follow
    wav_mode=wav_follow.reply(text,a)
    if phase in ("done","paused") and wav_mode:
        if wav_mode[0]=="hold":
            chat.add("user",text);return chat.result(wav_follow.HOLD,anchor=a)
        chat.add("user",text)
        evidence=saved_evidence(chat,a)
        if not evidence:return chat.result(wav_follow.HOLD)
        return wav_follow.handle_goal(chat,text,a,wav_mode,*evidence,progress)

    import goal_repair_follow068 as repair_follow
    follow=repair_follow.request(text,a)
    if phase in ("done","paused") and follow:
        chat.add("user",text)
        if chat.s.w.pending or chat.s.w.groups:return chat.result(repair_follow.PENDING,anchor=a)
        evidence=saved_evidence(chat,a)
        if not evidence:return chat.result(repair_follow.HOLD)
        return repair_follow.handle(chat,a,follow,*evidence)

    if phase=="revision_confirm" and t in revision.DECLINE:
        chat.add("user",text)
        back={k:v for k,v in a.items() if k!=revision.CANDIDATE};back["phase068"]="paused"
        return chat.result("Anulowałem poprawkę zakresu. Poprzedni plan bez zmian.",anchor=back)
    if phase=="revision_confirm" and t in revision.ACCEPT:return revision.confirm(chat,a,text,progress)
    if phase=="paused" and revision.looks(text):
        if portable.KEY in a:
            chat.add("user",text);return chat.result("Kod sposobu wiąże dokładne pliki. Odrzuć lokalny plan i podaj nowy kod z poprawnymi ścieżkami.",anchor=a)
        return revision.propose(chat,a,text)
    import goal_conclusion068 as conclusion
    if phase in ("done","paused") and conclusion.request(text):
        chat.add("user",text);return explain_previous(chat,a)
    import goal_report068
    report_request=goal_report068.request(text)
    if phase in ("done","paused") and report_request:
        chat.add("user",text)
        if report_request=="hold":return chat.result(goal_report068.MIXED,anchor=a)
        return goal_report068.handle(chat,a,saved_evidence(chat,a))

    if phase=="portable_confirm" and t in shape.DECLINE:
        chat.add("user",text);return chat.result("Anulowałem kontrolę kodu sposobu. Niczego nie odczytałem.")
    if phase=="portable_confirm" and t in shape.ACCEPT:
        restored=restore(chat,a);chat.add("user",text)
        if not restored:return chat.result(HOLD)
        g,targets=restored
        if g.reason!="portable" or portable.KEY in a:return chat.result(HOLD)
        return run_goal(chat,a["source068"],g,targets,{portable.KEY:sha(text)},progress)
    if phase=="reuse_confirm" and t in shape.DECLINE:
        chat.add("user",text);return chat.result("Anulowałem proponowaną kontrolę. Niczego nie odczytałem.")
    if phase=="reuse_confirm" and t in shape.ACCEPT:
        restored=restore(chat,a);chat.add("user",text)
        if not restored:return chat.result("Nie potwierdziłem aktualnego zapamiętanego sposobu. Niczego nie odczytałem.")
        g,targets=restored;record=shape.row_for(chat,targets,g.reason or None)
        if g.mode!="reuse" or not record or shape.fingerprint(record)!=a.get("reuse_record068"):return chat.result(HOLD)
        fields={"reuse_record068":a["reuse_record068"],"reuse_confirm068":sha(text)}
        if g.reason:fields["reuse_name069"]=g.reason
        learned=shape.goal_for(record,targets)
        if learned is None:return chat.result(HOLD)
        return run_goal(chat,a["source068"],learned,targets,fields,progress)
    # Keep one goal active while the user checks progress, instead of
    # sending an unrelated GitHub request or replacing task context.
    from task_status067 import request as status_request
    if status_request(text):
        recovered=restore(chat,a);chat.add("user",text)
        if recovered is None:return chat.result(HOLD)
        if phase=="family":answer="Czekam na wybór jednego rzeczywistego pliku z metadanych projektu. Niczego jeszcze nie odczytałem."
        elif phase=="targets":answer="Czekam na nazwy plików do tego lokalnego celu. Żaden odczyt jeszcze się nie rozpoczął."
        elif phase=="revision_confirm":answer="Czekam na Twój wybór, czy poprawić niepotwierdzony plik. Zachowany plan bez zmian."
        elif phase=="portable_confirm":answer="Czekam na Twój wybór, czy wykonać kontrolę kodu sposobu. Żaden odczyt jeszcze się nie rozpoczął."
        elif phase=="reuse_confirm":answer="Czekam na Twój wybór, czy wykonać zapamiętaną kontrolę. Żaden odczyt jeszcze się nie rozpoczął."
        elif phase=="hash_expected":answer="Czekam na oczekiwaną sumę SHA-256. Niczego jeszcze nie odczytałem."
        elif phase=="metric":answer="Czekam na doprecyzowanie rodzaju pomiaru. Żaden odczyt jeszcze się nie rozpoczął."
        elif phase=="resolve":answer="Czekam na wskazanie pliku "+str(a.get("need068",""))+". Żaden krok nie został jeszcze odczytany."
        elif phase in ("done","paused"):
            good=a.get("verified_count068");total=a.get("step_count068")
            if type(good) is not int or type(total) is not int or not 0<=good<=total<=MAX_STEPS:return chat.result(HOLD)
            answer=f"Plan lokalny {'zakończony' if phase=='done' else 'wstrzymany'}: {good}/{total} kroków ma odczyt narzędzia; {total-good} niepotwierdzonych. Nie wykonuję pracy w tle."
        else:return chat.result(HOLD)
        return chat.result(answer,anchor=a)
    reply_paths=target_reply(text)
    t=" ".join(fold(text).split()).rstrip(" .!?")
    retry=t in ("ponow nieudane kroki","sprobuj jeszcze raz","sprobuj ponownie","powtorz niepotwierdzone kroki")
    choose=selection.request(text)
    if choose is None and re.fullmatch(r"[1-9]|10",t):choose=int(t)
    metric_response=phase=="metric" and not reply_paths and (choose is not None or re.fullmatch(r"(?:wybieram |wybierz )?[1-3]",t) or metric_reply(text) is not None or pref.correction_like(text))
    expected_response=phase=="hash_expected" and (exact_expected(text) is not None or re.fullmatch(r"[a-f0-9]{1,128}",t) or t.startswith("oczekiwana suma"))
    if not ((phase=="targets" and reply_paths) or metric_response or expected_response or (phase=="family" and choose is not None) or (phase=="resolve" and (reply_paths or choose is not None)) or (phase=="paused" and retry)):return start_if_goal(chat,text,progress)
    if phase=="paused" and retry:return resume_existing(chat,text,progress)
    recovered=restore(chat,a)
    chat.add("user",text if valid_text(text) else "[Pominięto prywatny cel]")
    if not recovered:return chat.result(HOLD)
    g,targets=recovered;src=a["source068"]
    fields={k:a[k] for k in ("metric_source068","target_source068","overrides068",AUTO_FIELD,FAMILY_OPTIONS,FAMILY_CHOICE,"reuse_record068","reuse_confirm068","reuse_name069",portable.KEY,revision.KEY) if k in a}
    if phase=="family":
        family=sem.infer(source_text(chat,src));options=fields.get(FAMILY_OPTIONS)
        if family is None or not sem.valid_choices(family,options) or not isinstance(choose,int) or not 1<=choose<=len(options):return chat.result(HOLD,anchor=a)
        try:actual=sem.scan(chat,family)
        except InterruptedError:return chat.result("Przerwałem sprawdzanie metadanych. Niczego jeszcze nie odczytałem.",anchor=a)
        if actual!=options:return chat.result("Lista plików zmieniła się od pytania. Nie zgaduję wyboru; ponów cel. Niczego jeszcze nie odczytałem.")
        path=options[choose-1]
        if Path(path).suffix.lower()!=sem.supported(family):return chat.result("Dla tego formatu nie mam potwierdzonego lokalnego pomiaru. Wybierz inny wskazany plik; nie odczytałem treści.",anchor=a)
        targets=(path,);fields[AUTO_FIELD]=[path];fields[FAMILY_CHOICE]=sha(text)
    elif phase=="targets":
        targets=reply_paths
        if g.formats and set(Path(p).suffix.lower() for p in targets)!=set(g.formats):
            return chat.result("Potrzebuję nazw plików zgodnych z poprzednim celem: "+", ".join(x[1:].upper() for x in g.formats)+". Nie odczytałem jeszcze plików.",anchor=a)
        fields["target_source068"]=sha(text)
    elif phase=="hash_expected":
        if g.mode!="hash_expected":return chat.result(HOLD)
        if exact_expected(text) is None:return chat.result("Potrzebuję dokładnej oczekiwanej sumy SHA-256: 64 znaki 0–9 lub a–f. Niczego jeszcze nie odczytałem.",anchor=a)
        g=Goal("hash",g.targets,g.formats,expected=exact_expected(text));fields["metric_source068"]=sha(text)
    elif phase=="metric":
        m=metric_choice(text,g,targets)
        if not m:return chat.result("Wybierz jeden z podanych wyników. Niczego jeszcze nie odczytałem.",anchor=a)
        g=Goal(m,g.targets,g.formats);fields["metric_source068"]=sha(text)
    elif phase=="resolve":
        need=a.get("need068");choices=a.get("choices068",[])
        if need not in targets:return chat.result(HOLD)
        if reply_paths and len(reply_paths)==1:path=reply_paths[0];selected=[]
        elif isinstance(choices,list) and isinstance(choose,int) and 1<=choose<=len(choices)<=10:
            _,actual=locate(chat,need)
            if actual!=choices:return chat.result(HOLD)
            path=choices[choose-1];selected=choices
        else:return chat.result(HOLD)
        if Path(path).suffix.lower()!=Path(need).suffix.lower():return chat.result(HOLD)
        fields["overrides068"]=[p for p in fields.get("overrides068",[]) if p.get("target")!=need]+[{"target":need,"source":sha(text),"path":path,"choices":selected}]
    return run_goal(chat,src,g,targets,fields,progress)
