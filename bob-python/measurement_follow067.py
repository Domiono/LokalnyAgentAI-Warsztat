"""Preserve a verified measurement choice across conversational file changes."""
import re,hashlib
import artifact_intent065 as artifact
from natural_chat import fold
from project_read import scrub
from personal_memory import sensitive
from program_adapters import safe_path
from polite_read066 import normalize
from read_correction066 import parse
from readonly_follow065 import request as legacy_request,parse as legacy_parse
from readonly_batch065 import FAIL
KINDS={"csvstructure":".csv","json":".json","glbmeta":".glb","glb":".glb","png":".png","wav":".wav","zip":".zip","hash":None}
HOLD="Nie potwierdziłem, jaki pomiar pliku mam kontynuować. Najpierw wykonaj jedno sprawdzenie pliku w bieżącym projekcie."
BAD="Nie potwierdziłem nowego pliku dla tego samego pomiaru. Podaj plik właściwego typu; nie zmieniam rodzaju pomiaru."
PATH=r"[A-Za-z0-9_./-]{1,160}"
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
def request(text):
    if not isinstance(text,str) or len(text)>300:return None
    m=re.fullmatch(rf"(?iu)(?:a w przypadku pliku|sprawd(?:ź|z) tak samo (?:plik|w pliku)|a tak samo w pliku) ({PATH})[?!.]?",text.strip())
    if m:return (m[1].rstrip("!?."),True)
    prior=legacy_request(text)
    if prior and prior[0]=="file":return prior[1],False
    if re.match(r"^(?:sprawdz tak samo (?:plik|w pliku)|a tak samo w pliku|a w przypadku pliku)\b",fold(text)):return "",True
    return None

def source_text(chat,source):
    for role,content,reset in chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40").fetchall():
        if reset:break
        if role=="user" and digest(content)==source:return content
    return None

def parse_source(raw):
    if not raw:return None
    try:
        import file_health067
        health=file_health067.explicit(raw)
        if health:return health[0],health[1],False
        p=parse(raw)
        if not p or not p[1]:return None
        paths={args[0] for _,args in p[1]};kinds=tuple(k for k,_ in p[1])
        return (next(iter(paths)),kinds,p[2]) if len(paths)==1 and len(kinds)==len(set(kinds)) and all(k in KINDS for k in kinds) else None
    except (ValueError,TypeError,ArithmeticError):return None

def evidence(chat,text,cmd):
    path,kinds,amb=cmd
    prior=chat.last_anchor()
    normal=parse_source(text)
    if normal and normal[0]==path and normal[1]==kinds and normal[2]==amb:
        return {"measurement_source067":digest(text),"measurement_kinds067":list(kinds),"measurement_choice067":""}
    if not isinstance(prior,dict) or prior.get("kind")!="artifact_intent065" or prior.get("project")!=chat.project_key():return {}
    source=prior.get("measurement_source067");original=parse_source(source_text(chat,source))
    if original and original[0]==path and original[2] and len(kinds)==1 and kinds[0] in original[1] and artifact.choice(text,prior,chat.project_key())==cmd:
        return {"measurement_source067":source,"measurement_kinds067":list(kinds),"measurement_choice067":text}
    return {}

def validated_marker(chat,a):
    if not isinstance(a,dict) or a.get("project")!=chat.project_key() or a.get("kind")!="project_read":return None
    rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40").fetchall()
    source=a.get("measurement_source067")
    if source:
        origin=parse_source(source_text(chat,source));kinds=a.get("measurement_kinds067")
        if not origin or not isinstance(kinds,list):return None
        choice=a.get("measurement_choice067","")
        if origin[2]:
            c=artifact.choice(choice,{"kind":"artifact_intent065","project":chat.project_key(),"path":origin[0]},chat.project_key())
            if not c or tuple(kinds)!=c[1] or not any(role=="user" and not reset and raw==choice for role,raw,reset in rows):return None
        elif tuple(kinds)!=origin[1] or choice:return None
        return {"measurement_source067":source,"measurement_kinds067":kinds,"measurement_choice067":choice}
    return None

def previous(chat,a):
    if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("project")!=chat.project_key() or a.get("file_health_choice067") is True:return None
    rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40").fetchall()
    if len(rows)<2 or rows[0][0]!="assistant" or rows[1][0]!="user" or rows[0][2] or rows[1][2]:return None
    if a.get("measurement_source067"):return validated_marker(chat,a)
    raw=rows[1][1]
    if legacy_parse(raw) or a.get("readonly_follow065"):return None
    p=parse_source(raw)
    if p and not p[2]:return {"measurement_source067":digest(raw),"measurement_kinds067":list(p[1]),"measurement_choice067":""}
    return None

def legacy_context(chat,a):
    if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("project")!=chat.project_key():return False
    rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
    return len(rows)==2 and rows[0][0]=="assistant" and rows[1][0]=="user" and not rows[0][2] and not rows[1][2] and legacy_parse(a.get("readonly_follow065",rows[1][1])) is not None
def handle(chat,text,cmd,e):
    path,_=cmd;chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Pominięto prywatny pomiar]")
    if e is None:return chat.result(HOLD)
    kinds=e["measurement_kinds067"]
    if not path or sensitive(path) or scrub(path)!=path or any(KINDS[k] and not path.lower().endswith(KINDS[k]) for k in kinds):return chat.result(BAD)
    try:safe_path(chat.s.w.root,path)
    except (ValueError,OSError):return chat.result(BAD)
    import natural_read_plan066 as plan
    ops=[(k,(path,None) if k=="hash" else (path,)) for k in kinds]
    report=plan.step_report(chat,("",ops,None))
    if FAIL in report:return chat.result(BAD)
    return chat.result("Kontynuuję ten sam rodzaj pomiaru dla pliku "+path+":\n"+report+"\nOdczyt lokalny, bez zmian.",anchor={"kind":"project_read","project":chat.project_key(),**e})
