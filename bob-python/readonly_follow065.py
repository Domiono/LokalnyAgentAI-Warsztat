"""Resolve a short local-read follow-up against the immediately preceding scoped result."""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from readonly_batch065 import csv_stats054,json_keys052,file_hash055,glb_bounds059,FAIL
from program_adapters import safe_path
HOLD="Nie zmieniam kontekstu odczytu. Najpierw wykonaj jedno sprawdzenie pliku CSV, JSON, GLB lub SHA-256 w bieżącym projekcie."
BAD="Nie potwierdziłem nowego odczytu. Podaj plik właściwego typu albo prawidłowy nagłówek CSV."
PATH=r"[A-Za-z0-9_./-]{1,160}"
COL=r"[A-Za-z0-9_ąćęłńóśźżĄĆĘŁŃÓŚŹŻ .-]{1,80}"
def request(text):
    if not isinstance(text,str) or len(text)>240:return None
    m=re.fullmatch(rf"(?iu)(?:a |teraz )(?:(?:w |dla )pliku|plik) ({PATH})[?!.]?",text.strip())
    if m:return ("file",m[1].rstrip("!?."))
    m=re.fullmatch(rf"(?iu)(?:a |teraz )kolumn(?:a|ę|e|y) ({COL})[?!.]?",text.strip())
    if m:return ("column",m[1].strip().rstrip("."))
    return None
def parse(command):
    if not isinstance(command,str) or len(command)>240 or sensitive(command) or scrub(command)!=command:return None
    checks=(("csv",csv_stats054.request(command)),("json",json_keys052.requested(command)),("hash",file_hash055.request(command)),("glb",glb_bounds059.request(command)))
    selected=[(k,v if isinstance(v,tuple) else (v,)) for k,v in checks if v is not None]
    return selected[0] if len(selected)==1 else None
def new_command(prior,requested):
    decoded=parse(prior)
    if not decoded:return None
    kind,args=decoded;mode,value=requested;path=args[0]
    if mode=="column":
        if kind!="csv" or not value:return None
        command=f"Podsumuj kolumnę {value} w pliku {path}"
    else:
        # Never reuse expected hash of another file.
        suffix={"csv":".csv","json":".json","glb":".glb"}.get(kind)
        if suffix and not value.lower().endswith(suffix):return None
        command={"csv":lambda:f"Podsumuj kolumnę {args[1]} w pliku {value}","json":lambda:f"Sprawdź duplikaty kluczy w pliku {value}","hash":lambda:f"Sprawdź SHA-256 pliku {value}","glb":lambda:f"Sprawdź wymiary siatek GLB w pliku {value}"}[kind]()
    parsed=parse(command)
    return (command,parsed) if parsed and parsed[0]==kind else None
def handle(chat,text,cmd,anchor):
    valid=(isinstance(anchor,dict) and anchor.get("kind")=="project_read" and anchor.get("project")==chat.project_key())
    prior=None
    if valid:
        rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
        if len(rows)==2 and rows[0][0]=="assistant" and rows[1][0]=="user" and not rows[0][2] and not rows[1][2]:
            prior=anchor.get("readonly_follow065",rows[1][1])
    rewrite=new_command(prior,cmd) if prior else None
    chat.add("user",text)
    if not valid or not parse(prior):return chat.result(HOLD)
    if not rewrite:return chat.result(BAD)
    command,(kind,args)=rewrite
    try:
        safe_path(chat.s.w.root,args[0])
        answer={"csv":csv_stats054.run,"json":json_keys052.run,"hash":file_hash055.run,"glb":glb_bounds059.run}[kind](chat.s.w,*args)
    except (ValueError,OSError,TypeError,UnicodeError,OverflowError,RecursionError):return chat.result(BAD)
    return chat.result("Kontynuuję ten sam rodzaj odczytu: "+command+".\n"+answer,anchor={"kind":"project_read","project":chat.project_key(),"readonly_follow065":command})
