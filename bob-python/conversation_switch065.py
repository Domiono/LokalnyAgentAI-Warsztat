"""Explicitly resume a selected earlier artifact/text within current chat and project."""
import json,re
from natural_chat import fold
from local_app_preview064 import verified
NAME=re.compile(r'[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.html',re.I)
MISSING="Nie widzę pasującego tekstu albo programu w bieżącej rozmowie i projekcie."
STALE="Nie wróciłem do programu: nie potwierdziłem aktualnych bajtów. Wybierz właściwy projekt albo utwórz nową kopię."
HELP="Wybierz zapisany program po nazwie. Niczego jeszcze nie zmieniam."
TYPES={"programu":None,"kalkulatora":"calculator","formularza":"form"}
def request(text):
    if not isinstance(text,str) or len(text)>160:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if t in ("pokaz konteksty rozmowy","do czego mozemy wrocic","pokaz zapisane programy"):return ("list",None,None)
    if re.fullmatch(r"(?:wroc|powroc) do (?:ostatniego|poprzedniego) (?:tekstu|opowiadania|odpowiedzi pisemnej)",t):return ("writing",None,None)
    m=re.fullmatch(r"(?:wroc|powroc) do (?:(ostatniego|poprzedniego) )?(programu|kalkulatora|formularza)(?: ([a-z0-9_-][a-z0-9_.-]{0,80}\.html))?",t)
    if not m or (m[1] and m[3]):
        return ("invalid",None,None) if re.match(r"(?:wroc|powroc) do (?:(?:ostatniego|poprzedniego) )?(?:programu|kalkulatora|formularza)\b",t) else None
    return ("latest" if m[1] else "select",TYPES[m[2]],m[3])
def retained(chat):
    floor=chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
    rows=chat.db.execute("""SELECT m.content,a.detail FROM chat_messages m JOIN chat_anchors a ON a.message_id=m.id
        WHERE m.id>? AND m.role='assistant' ORDER BY m.id DESC LIMIT 40""",(floor,)).fetchall()
    for content,raw in rows:
        try:
            a=json.loads(raw)
            if isinstance(a,dict):yield content,a
        except (ValueError,TypeError,RecursionError):continue
def select(entries,project,cmd):
    mode,kind,name=cmd;programs={};writing=None
    if mode=="invalid":return HELP,None,None
    for content,a in entries:
        if a.get("kind")=="writing" and writing is None and isinstance(content,str) and 1<=len(content)<=8000 and "\0" not in content:
            writing=content
        n=a.get("name")
        if (a.get("kind")=="local_app064" and a.get("project")==project and a.get("app") in ("calculator","form") and
                isinstance(n,str) and NAME.fullmatch(n) and (kind is None or a["app"]==kind)):
            key=n.lower()
            if key not in programs:programs[key]=a
            # A different filename differing only in ASCII case is ambiguous on Windows.
            elif programs[key] is not None and programs[key]["name"]!=n:programs[key]=None
    labels=[a["name"] for a in programs.values() if a is not None]
    if mode=="list":
        if not labels and writing is None:return MISSING,None,None
        return ("Konteksty zachowane w rozmowie (programy sprawdzę przed wznowieniem): "+
                ("; ".join(labels[:8])+("; …" if len(labels)>8 else "") if labels else "brak programów")+
                (". Możesz też wrócić do ostatniego tekstu." if writing is not None else ".")),None,None
    if mode=="writing":
        return ("Wróciłem do ostatniego tekstu.",{"kind":"writing"},writing) if writing is not None else (MISSING,None,None)
    if name:
        a=programs.get(name)
        return ("",a,None) if a is not None else (MISSING,None,None)
    if mode=="latest":
        a=next(iter(programs.values()),None)
        return ("",a,None) if a is not None else (MISSING,None,None)
    if len(programs)==1 and labels:return "",next(iter(programs.values())),None
    return (HELP+" Dostępne: "+", ".join(labels[:8]) if labels else MISSING),None,None
def handle(chat,text,cmd):
    answer,a,writing=select(retained(chat),chat.project_key(),cmd)
    chat.add("user",text)
    if a is None:return chat.result(answer)
    if writing is not None:
        # exact last authorial result; do not extend/rewrite it without a request
        return chat.result(writing,anchor={"kind":"writing"})
    try:
        verified(chat,a)
    except ValueError:return chat.result(STALE)
    restored=dict(a);restored.pop("preview",None)
    return chat.result("Wróciłem do programu "+a["name"]+". Potwierdziłem jego bajty; nic nie zmieniłem. Teraz możesz poprosić o podgląd lub kolejną zmianę.",anchor=restored)
