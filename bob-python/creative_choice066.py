"""Revalidate a shared-subject creative clarification, then use local bounded planners.
No private or remote source, no external action, no inferred missing asset."""
import re
from natural_chat import fold
from text_workshop065 import digest,valid
from creative_intent import explicit_creative,engine_choice,local_only,MEDIA,MODEL,MATERIAL
from photo_chat059 import sensitive
from polite_read066 import MIXED
HEAD=r"(?:zdj(?:ę|e)ci(?:e|a|u)|obraz(?:u)?|fotografi(?:ę|e|i|a)|fotk(?:ę|e|a|i)|portret(?:u)?|ilustracj(?:ę|e|i|a)|wizualizacj(?:ę|e|i|a)|render(?:u)?|model(?:u)?\s+3d|tekstur(?:ę|e|y|a)|materia(?:ł|l)(?:u)?\s+pbr)"
MOD=r"(?:now\w*|prost\w*|realistycz\w*|fotorealistycz\w*|ładn\w*|ladn\w*|kolorow\w*|szczegółow\w*|szczegolow\w*|drewnian\w*|metalow\w*|czerwon\w*|niebiesk\w*|brązow\w*|brazow\w*|czarn\w*|biał\w*|bial\w*|wysokiej jakości|wysokiej jakosci|szybk\w*)"
PAIR=re.compile(rf"(?iu)(?<!\w)((?:{MOD}\s+){{0,3}})({HEAD})\s+(?:i|oraz|lub|albo)\s+((?:{MOD}\s+){{0,3}})({HEAD})\s+(.+)")
LABELS={"image":"obraz","model3d":"model 3D","material":"tekstura PBR"}
HOLD="Nie potwierdziłem, którego wcześniejszego opisu dotyczy wybór. Podaj jeden efekt i opis ponownie."
UNSUPPORTED="Wybrany wariant nie pasuje do dostępnego lokalnego sposobu tworzenia. Wybierz inny rezultat z tej samej prośby albo opisz go osobno."
def kind(head):
    t=fold(head)
    if t.startswith("model"):return "model3d"
    if t.startswith(("tekstur","material")):return "material"
    return "image"
def noun(head):
    t=fold(head)
    if kind(head)=="model3d":return "model 3D"
    if kind(head)=="material":return "teksturę"
    if t.startswith(("zdjec","fotografi","fotk")):return "zdjęcie"
    if t.startswith("portret"):return "portret"
    if t.startswith("ilustracj"):return "ilustrację"
    if t.startswith("wizualizacj"):return "wizualizację"
    if t.startswith("render"):return "render"
    return "obraz"
def parse(text):
    if not isinstance(text,str) or len(text)>350 or not valid(text) or sensitive(text) or engine_choice(fold(text)) is not None or explicit_creative(text)!="creative_multi":return None
    if re.search(r"\b(?:zdalnie|online|w chmurze|przez githuba?|na githubie)\b",fold(text)):return None
    m=PAIR.search(text)
    if not m or any(pattern.search(fold(text[:m.start()])) for pattern in (MEDIA,MODEL,MATERIAL)):return None
    first,second=kind(m[2]),kind(m[4]);subject=m[5].strip()
    if re.search(rf"(?iu)\b(?:i|lub|albo|oraz)\s+(?:{MOD}\s+){{0,3}}{HEAD}",subject):return None
    if first==second or len(subject)<2 or ";" in subject or "\n" in subject or "\r" in subject or re.search(r"(?iu)https?://|[/\\]|\.[a-z][a-z0-9]{1,5}\b",subject) or MIXED.search(fold(subject)):return None
    return [(first,(m[1]+noun(m[2])).strip()),(second,(m[3]+noun(m[4])).strip())],subject
def prepare(text):
    parsed=parse(text)
    if parsed is None:return None
    choices,subject=parsed
    return ("Dwa możliwe rezultaty z tego samego opisu: "+", ".join(f"{i+1}. {LABELS[k]}" for i,(k,_) in enumerate(choices))+". Wybierz numer lub nazwę. Przygotuję wyłącznie lokalny opis, szkic lub teksturę; bez wysyłania do GitHuba.",{"kind":"creative_choice066","source_sha066":digest(text),"choices066":[k for k,_ in choices]})
def requested(text,a):
    if not isinstance(a,dict) or a.get("kind")!="creative_choice066" or not isinstance(text,str) or len(text)>80:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    t=re.sub(r"^(?:wybieram|chce|poprosze|wole|prosze o) ","",t)
    aliases={"obraz":"image","zdjecie":"image","fotografie":"image","fotografia":"image","ilustracje":"image","model":"model3d","model 3d":"model3d","teksture":"material","tekstura":"material","material pbr":"material","tekstura pbr":"material","oba":"both","obie":"both","obydwa":"both"}
    if t in ("1","2"):return int(t)
    return aliases.get(t)
def original(chat,a):
    wanted=a.get("source_sha066")
    if not isinstance(wanted,str) or not re.fullmatch(r"[a-f0-9]{64}",wanted):return None
    floor=chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
    for (text,) in chat.db.execute("SELECT content FROM chat_messages WHERE id>? AND role='user' ORDER BY id DESC LIMIT 40",(floor,)):
        if digest(text)!=wanted:continue
        parsed=parse(text)
        if parsed and [k for k,_ in parsed[0]]==a.get("choices066"):return parsed
    return None
def handle(chat,text,choice,a):
    parsed=original(chat,a);chat.add("user",text)
    if parsed is None:return chat.result(HOLD)
    choices,subject=parsed
    if choice=="both":return chat.result("Najpierw wybierz jeden rezultat, potem drugi osobno: "+", ".join(LABELS[k] for k,_ in choices)+".",anchor=a)
    chosen=choices[choice-1] if type(choice) is int else next((r for r in choices if r[0]==choice),None)
    if chosen is None:return chat.result(UNSUPPORTED,anchor=a)
    k,head=chosen;command="Zrób "+head+" "+subject
    if not local_only(command):command+=" lokalnie"
    if k=="image":
        from photo_chat059 import plan
        try:return plan(chat,command,"image")
        except (ValueError,OSError):return chat.result(UNSUPPORTED,anchor=a)
    if k=="model3d":
        from template_preset import parse as preset,size_note
        from local_blender059 import plan
        recipe=preset(command)
        if recipe is None:return chat.result(UNSUPPORTED,anchor=a)
        return plan(chat,recipe,"Prosty lokalny model 3D "+size_note(command)+".")
    from chat_agent import material_kind
    import material_chat059
    material=material_kind(command)
    if material is None:return chat.result(UNSUPPORTED,anchor=a)
    try:recipe=material_chat059.parse(command,material)
    except material_chat059.Invalid:return chat.result(UNSUPPORTED,anchor=a)
    return material_chat059.save(chat,recipe)
