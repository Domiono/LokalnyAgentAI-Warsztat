"""Read bounded, explicit Godot declarations. Never load a scene or evaluate user code."""
import re
from agent import digest
from natural_chat import fold
from program_adapters import safe_path

SCOPE="godot_timing059"
BAD="Nie potwierdziłem ustawień. Wybierz folder z jednoznacznym plikiem project.godot w formacie Godota 4."
STALE="Projekt lub konfiguracja się zmieniły. Napisz „Sprawdź wydajność projektu Godot”."
FPS="application/run/max_fps"
TICKS="physics/common/physics_ticks_per_second"
STEPS="physics/common/max_physics_steps_per_frame"
WIDTH="display/window/size/viewport_width"
HEIGHT="display/window/size/viewport_height"
NAMES={FPS:"Limit FPS", TICKS:"Kroki fizyki na sekundę", STEPS:"Maks. kroków na klatkę",
       WIDTH:"Szerokość widoku", HEIGHT:"Wysokość widoku"}
TAGS={"":"baza","mobile":"mobile","android":"android","desktop":"desktop","windows":"windows"}
TOPICS={"fps":(FPS,),"physics":(TICKS,STEPS),"size":(WIDTH,HEIGHT),"all":tuple(NAMES)}
DIRECT={
    "all":("sprawdz wydajnosc projektu godot","sprawdz ustawienia wydajnosci godota",
           "pokaz parametry wydajnosci w godocie","pokaz ustawienia fps i fizyki w godocie"),
    "fps":("jaki mam limit fps w godocie","jaki mam limit fps w projekcie",
           "jaki jest limit fps w projekcie godot","sprawdz limit fps w godocie"),
    "physics":("ile krokow fizyki na sekunde ma projekt godot","sprawdz fizyke w project.godot"),
    "size":("jaka jest rozdzielczosc widoku w godocie","jaka jest rozdzielczosc projektu godot"),
}
FOLLOW={
    "fps":("a jaki limit fps","a ile fps","a limit fps"),
    "physics":("a fizyka","a ile krokow fizyki","a ile krokow fizyki na sekunde"),
    "size":("a rozdzielczosc","a jaka jest rozdzielczosc","a jaki rozmiar widoku"),
}
QUESTION=re.compile(r"(czy (?:projekt )?godot nadazy z fizyka przy|a przy) ([1-9][0-9]{0,2}) fps")


def request(text,prior):
    if not isinstance(text,str) or len(text)>240:
        return None
    t=re.sub(r"[ \t]+"," ",fold(text).rstrip(" .!?"))
    t=re.sub(r"^(?:bob,? |prosze )","",t)
    for topic,forms in DIRECT.items():
        if t in forms:
            return topic,0,False
    m=QUESTION.fullmatch(t)
    if m and m[1]!="a przy":
        return "physics",int(m[2]),False
    if isinstance(prior,dict) and prior.get("scope")==SCOPE and prior.get("kind")=="project_read":
        if m:
            return "physics",int(m[2]),True
        for topic,forms in FOLLOW.items():
            if t in forms:
                return topic,0,True
    return None


def require(ok):
    if not ok:
        raise ValueError(BAD)


def declarations(source):
    require(len(source.encode("utf-8"))<=80000 and "\0" not in source and not re.search(r"\r(?!\n)",source))
    text=source.removeprefix("\ufeff").replace("\r\n","\n")
    # Ignore every continuation of a composite value. A header-looking string
    # inside an action map must never be treated as a project section.
    stack=[]
    section=""
    version=False
    rows={}
    variants=set()
    seen=set()
    for no,raw in enumerate(text.split("\n"),1):
        more=bool(stack)
        quote=escaped=False
        for i,c in enumerate(raw):
            if quote:
                if escaped:escaped=False
                elif c=="\\":escaped=True
                elif c=='"':quote=False
            elif c=='"':quote=True
            elif c==";":
                raw=raw[:i]
                break
            elif c in "[({":
                require(len(stack)<64)
                stack.append(c)
            elif c in "])}":
                require(stack and stack.pop()=={"]":"[",")":"(","}":"{"}[c])
        require(not quote)
        line=raw.strip(" \t")
        if more or not line:
            continue
        if line.startswith("["):
            head=re.fullmatch(r"\[([a-zA-Z0-9_./-]{1,120})\]",line)
            require(version and head and not stack)
            section=head[1]
            continue
        key,eq,value=line.partition("=")
        key=key.strip(" \t")
        value=value.strip(" \t")
        require(eq and key and value)
        if not section:
            require(not version and key=="config_version" and value=="5")
            version=True
            continue
        if section not in ("application","physics","display"):
            continue
        require(re.fullmatch(r"[a-zA-Z0-9_./-]{1,200}",key))
        full=section+"/"+key
        base,dot,tag=full.partition(".")
        if base not in NAMES:
            continue
        require(full not in seen and (not dot or tag) and not stack)
        seen.add(full)
        if tag not in TAGS:
            variants.add(base)
            continue
        require(re.fullmatch(r"(?:0|[1-9][0-9]{0,5})",value))
        number=int(value)
        require(number>0 or base==FPS)
        rows[(base,tag)]=(number,no)
    require(version and not stack)
    return rows,variants


def report(parsed,topic,target):
    rows,variants=parsed
    keys=TOPICS[topic]
    out=[]
    if target:
        overrides=any(k in variants or any((k,t) in rows for t in TAGS if t) for k in keys)
        if overrides or not all((k,"") in rows for k in keys):
            out.append("Nie wyliczę jednego wyniku. Brakuje wartości bazowych albo istnieją warianty fizyki.")
        else:
            ticks=rows[(TICKS,"")][0]
            maximum=rows[(STEPS,"")][0]
            needed=(ticks+target-1)//target
            out.append(f"Przy {target} FPS potrzeba do {needed} kroków na klatkę. Limit wynosi {maximum}.")
            out.append("Limit wystarcza w tym obliczeniu." if needed<=maximum else "Za mały limit. Fizyka może zwolnić.")
            out.append("Zakładam równy czas klatek i normalne tempo gry.")
    for key in keys:
        for tag,group in TAGS.items():
            row=rows.get((key,tag))
            if row is not None:
                number,no=row
                value="0 (bez limitu w tym polu)" if number==0 else str(number)
                out.append(f"{NAMES[key]} ({group}): {value} [project.godot:{no}]")
            elif not tag:
                out.append(NAMES[key]+" (baza): brak wpisu.")
        if key in variants:
            out.append(NAMES[key]+" ma też inne warianty. Nie ustalam ich priorytetu.")
    out.append("To deklaracje pliku. Pomiar FPS i wybór aktywnych wariantów wymagają uruchomienia gry.")
    return "\n".join(out)


def read(w):
    with safe_path(w.root,"project.godot",{".godot"}).open("rb") as stream:
        raw=stream.read(80001)
    require(len(raw)<=80000)
    return raw.decode("utf-8")


def run(chat,req,prior):
    topic,target,follow=req
    project=chat.project_key()
    if follow and project!=prior.get("project"):
        return STALE,None
    try:
        body=read(chat.s.w)
        stamp=digest(body)
        if follow and stamp!=prior.get("stamp"):
            return STALE,None
        answer=report(declarations(body),topic,target)
        if project!=chat.project_key() or body!=read(chat.s.w):
            return STALE,None
    except (OSError,ValueError,TypeError):
        return (STALE if follow else BAD),None
    return answer,{"kind":"project_read","scope":SCOPE,"project":project,"stamp":stamp}
