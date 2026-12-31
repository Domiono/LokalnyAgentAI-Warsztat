"""Explicit explainable retrieval of verified read intent lessons, never auto-dispatch."""
import re
from natural_chat import fold
from agent import digest
from personal_memory import sensitive
from project_read import scrub
import intent_corrections066 as lessons
import read_feedback067 as feedback
import intent_health067 as health
import read_adaptation068 as adaptation
from capture_time053 import now_ms

BAD="Nie znalazłem bezpiecznego podobnego odczytu. Podaj krótkie pytanie o lokalny odczyt; nie zgaduję ani nie uruchamiam narzędzi."
STALE="Lista podobnych odczytów nie jest już aktualna. Ponownie poproś o podobny odczyt w tym projekcie."
STOP=set("sprawdz pokaz podsumuj policz ile jaki jaka jakie odczytaj zweryfikuj mi prosze ten tego tej w z za na do dla o i oraz od po dane pliku projektu stan wynik ostatni ostatniego aktualny obecny".split())
# Deliberately narrow morphological reductions, not fuzzy spelling or invented semantic equivalences.
SUFFIX=re.compile(r"(?:owego|owej|owych|owymi|owemu|owego|ami|ach|owie|owi|owym|owe|owy|owa|iem|ego|emu|ami|ach|owa|owa|ow|om|ie|ia|em|ym|a|u|y|e|i)$")
BLOCK=re.compile(r"\b(?:usun|usuw|skas|kasuj|zapis|nadpis|zmien|napraw|popraw|uruch|wyslij|wysyl|opublik|publik|zainstal|pobier|pobierz|przeni|wygener|generuj|wykon|github|internet|sieci|token|hasl|tajne|prywatn|sekret|udostep|przesl)\w*")
LABELS={"csv":"statystyka CSV","json":"klucze JSON","hash":"suma SHA-256","glb":"geometria GLB"}
def request(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip()
    m=re.fullmatch(r"(?iu)(?:znajdź|znajdz|pokaż|pokaz) podobny (?:zapamiętany |zapamietany )?odczyt\s*:\s*(.+)",t)
    if m:return "search",m[1].strip()
    if re.match(r"^(?:znajdz|pokaz) podobny (?:zapamietany )?odczyt\b",fold(t)):return "bad",None
    m=re.fullmatch(r"(?iu)wybierz (?:zapamiętany|zapamietany) odczyt\s+([1-3])[.!?]?",t)
    if m:return "select",int(m[1])
    if fold(t).startswith("wybierz zapamietany odczyt"):return "bad",None
    return None

def tokens(text):
    if not lessons.phrase_shape(text) or sensitive(text) or scrub(text)!=text or BLOCK.search(fold(text)):return None
    result=set()
    for w in re.findall(r"[a-z0-9]+",fold(text)):
        if w in STOP or len(w)<4:continue
        stem=SUFFIX.sub("",w)
        result.add(stem if len(stem)>=4 else w)
    return result if len(result)>=2 else None

def similarity(query,phrase):
    a,b=tokens(query),tokens(phrase)
    if not a or not b:return None
    same=a&b;union=a|b
    if len(same)<2 or same!=a or 3*len(same)<2*len(union):return None
    return (len(same)*100//len(union),len(same))

def candidates(raw,project,query,exists,limit=3):
    if not lessons.SHA.fullmatch(project) or not tokens(query):return []
    rows=lessons.load(raw).get(project,{})
    out=[]
    for key,row in rows.items():
        score=similarity(query,row[0])
        if score is None:continue
        try:
            if not lessons.phrase_ok(row[0]):continue
            plan,fp,path=lessons.target(row[1])
            if fp!=row[2] or not exists(path):continue
            out.append((key,row[0],LABELS[plan[0][0]],score))
        except (ValueError,OSError,TypeError,KeyError,UnicodeError):continue
    return sorted(out,key=lambda r:(-r[3][0],-r[3][1],r[0]))[:limit]

def search(raw,project,query,exists,feedback_raw="{}",clock=now_ms,health_raw="{}"):
    rows=candidates(raw,project,query,exists,limit=12)
    if not rows:return BAD,None
    ctx=feedback.context(tokens(query));known=lessons.load(raw).get(project,{})
    health_omitted=sum(health.blocked(health_raw,project,known[r[0]]) for r in rows)
    rows=[r for r in rows if not health.blocked(health_raw,project,known[r[0]])]
    if not rows:return health.HELD,None
    stamp=clock()
    prefs={r[0]:feedback.preference(feedback_raw,project,ctx,feedback.definition(known[r[0]]),stamp) for r in rows}
    groups=adaptation.groups(rows,known)
    promoted=adaptation.promotions(rows,known,project,ctx,feedback_raw,stamp)
    omitted=sum(p=="reject" for p in prefs.values())
    rows=[r for r in rows if prefs[r[0]]!="reject"]
    rows=sorted(rows,key=lambda r:(-r[3][0],-r[3][1],r[0] not in promoted))
    rows=sorted(rows,key=lambda r:prefs[r[0]]!="accept")[:3]
    if not rows:return "W tym samym kontekście wcześniej odrzuciłeś wszystkie pasujące propozycje. Napisz „Usuń wybory zapamiętanych odczytów”, aby ponownie je rozważyć.",None
    answer=["Podobne zapamiętane odczyty tego projektu. To propozycje na podstawie wspólnych słów, nie pewność intencji."]
    for i,(k,label,kind,_) in enumerate(rows,1):
        answer.append(f"{i}. {label} ({kind})"+(" — Twój wcześniej potwierdzony wybór" if prefs[k]=="accept" else " — sugeruję na podstawie podobnych, wcześniej potwierdzonych wyborów" if k in promoted else ""))
    if health_omitted:answer.append(f"Pominąłem {health_omitted} odczytów niepotwierdzonych w ostatnim audycie tej definicji.")
    if omitted:answer.append(f"Pominąłem {omitted} propozycji wcześniej przez Ciebie odrzuconych dla tego samego zestawu słów.")
    answer.append("Napisz „Wybierz zapamiętany odczyt 1” (lub numer innej propozycji). Dopiero wtedy pokażę polecenie; nie wykonuję odczytu.")
    return "\n".join(answer),{"kind":"local_chat_history","scope":"intent_candidates066","project":project,"version":digest(raw),"keys":[r[0] for r in rows],"context":ctx,"adaptive_members068":{r[0]:groups[r[0]] for r in rows if r[0] in groups},"feedback_version":digest(feedback_raw),"health_version":digest(health_raw)}

def select(raw,project,number,anchor,exists,health_raw="{}"):
    if (not isinstance(anchor,dict) or anchor.get("kind")!="local_chat_history" or anchor.get("scope")!="intent_candidates066"
        or anchor.get("project")!=project or anchor.get("version")!=digest(raw)):return STALE
    keys=anchor.get("keys")
    if type(keys) is not list or not 1<=len(keys)<=3 or type(number) is not int or not 1<=number<=len(keys):return STALE
    key=keys[number-1];rows=lessons.load(raw).get(project,{})
    row=rows.get(key) if isinstance(key,str) else None
    if not row or not lessons.phrase_ok(row[0]):return STALE
    if health.blocked(health_raw,project,row):return health.HELD
    try:
        _,fp,path=lessons.target(row[1])
        if fp!=row[2] or not exists(path):return STALE
    except (ValueError,OSError,TypeError,KeyError,UnicodeError):return STALE
    return "Wybrany zapamiętany odczyt: "+row[0]+"\nZalecane polecenie:\n"+row[1]+"\nPotwierdziłem parser i dostępność pliku; jeszcze go nie odczytuję. Wyślij to polecenie samodzielnie."

def handle(chat,command,anchor):
    mode,q=command
    if mode=="bad":return BAD,None
    try:
        raw=lessons.stored(chat);project=chat.project_key();fr=feedback.stored(chat);hr=health.stored(chat)
        exists=lambda p:lessons.existing_path(chat.s.w,p)
        if mode=="search":answer,detail=search(raw,project,q,exists,fr,health_raw=hr)
        else:
            if isinstance(anchor,dict) and "feedback_version" in anchor and anchor["feedback_version"]!=digest(fr):return STALE,None
            if isinstance(anchor,dict) and "health_version" in anchor and anchor["health_version"]!=digest(hr):return STALE,None
            answer,detail=select(raw,project,q,anchor,exists,hr),None
            if answer not in (STALE,health.HELD) and isinstance(anchor,dict) and feedback.sha(anchor.get("context")):
                k=anchor["keys"][q-1];row=lessons.load(raw)[project][k]
                detail={"kind":"local_chat_history","scope":"intent_selected067","project":project,"version":digest(raw),"context":anchor["context"],"key":k,"definition":feedback.definition(row)}
                members=anchor.get("adaptive_members068")
                if isinstance(members,dict):
                    cluster=adaptation.validate_members(members.get(k),lessons.load(raw)[project],k,exists,hr,project)
                    if cluster:detail["adaptive_cluster068"]=cluster
                answer+="\nJeśli to zły wybór, napisz „Odrzuć tę zapamiętaną propozycję”. Po wykonaniu odczytu możesz napisać „Ten zapamiętany odczyt był trafny”."
        if project!=chat.project_key() or raw!=lessons.stored(chat) or fr!=feedback.stored(chat) or hr!=health.stored(chat):return STALE,None
        return answer,detail
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,RecursionError):return BAD,None
