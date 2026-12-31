"""Plan/execute a bounded sequence of named local read-only tools without model or writes."""
import re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
import everyday059,csv_stats054,json_keys052,file_hash055,glb_bounds059
from program_adapters import safe_path
LEAD=re.compile(r"^(?:zrob|wykonaj|sprawdz|policz) (?:po kolei|kolejno)\s*:")
BAD="Plan nie został uruchomiony. Podaj 2–6 osobnych lokalnych sprawdzeń po średnikach lub w nowych wierszach: przeliczenia jednostek, daty, statystyki CSV, klucze JSON, wymiary GLB lub SHA-256."
HOLD="Plan nie został uruchomiony: krok {i} nie jest obsługiwanym lokalnym odczytem. Żadnego polecenia nie wykonuję przez model, internet ani powłokę."
PRIVATE="Plan nie został uruchomiony: użyj zwykłych poleceń bez danych dostępowych."
FAIL="Nie potwierdziłem odczytu tego kroku w wybranym projekcie."
def request(text):
    if not isinstance(text,str):return None
    # Fold only prefix; preserve original case-sensitive SI units and paths.
    m=LEAD.match(fold(text))
    if not m:return None
    if len(text)>1440:return ()
    body=text[text.find(":")+1:]
    rows=tuple(re.sub(r"^(?:[1-6][.)]|[-•]) +","",s.strip()) for s in re.split(r"[;\n]+",body) if s.strip())
    if not 2<=len(rows)<=6 or any(not 1<=len(s)<=240 for s in rows):return ()
    return rows
def plan(rows):
    if not rows:return None,BAD
    out=[];previous=None
    for i,step in enumerate(rows,1):
        if sensitive(step) or scrub(step)!=step:return None,PRIVATE
        checks=(("csv",csv_stats054.request(step)),("json",json_keys052.requested(step)),("hash",file_hash055.request(step)),("glb",glb_bounds059.request(step)))
        chosen=[(kind,args) for kind,args in checks if args is not None]
        if len(chosen)>1:return None,HOLD.format(i=i)
        if chosen:
            kind,args=chosen[0];args=args if isinstance(args,tuple) else (args,)
            out.append((kind,args,None));previous=None
        else:
            local=everyday059.run(step,previous)
            if local is None:return None,HOLD.format(i=i)
            answer,previous=local
            out.append(("everyday",(answer,),previous))
    return out,None
def execute(w,prepared):
    # All steps classified before any file read. Independently named read errors
    # do not affect other steps; no automatic retry/fallback to executable tools.
    lines=["Wyniki planu lokalnych odczytów:"]
    has_file=False;last=None
    for i,(kind,args,context) in enumerate(prepared,1):
        last=context
        try:
            if kind=="everyday":answer=args[0]
            else:
                has_file=True
                # Reuse pre-existing path guard, irrespective of individual adapter.
                path=args[0];safe_path(w.root,path)
                answer={"csv":csv_stats054.run,"json":json_keys052.run,"hash":file_hash055.run,"glb":glb_bounds059.run}[kind](w,*args)
            if not isinstance(answer,str) or len(answer)>1000:answer=FAIL
        except (ValueError,OSError,TypeError,UnicodeError,OverflowError,RecursionError):answer=FAIL
        lines.append(f"{i}. {answer}")
    lines.append("Każdy krok ma osobny wynik. Nie uruchamiam kodu ani sieci i nie zmieniam plików.")
    return "\n".join(lines),has_file,last
def handle(chat,text,rows):
    prepared,error=plan(rows)
    chat.add("user",text)
    if error:return chat.result(error)
    import learn_routine067
    project=chat.project_key()
    if project and learn_routine067.eligible(rows) is not None:
        answer,hashes=learn_routine067.observe(chat.s.w,rows)
        if chat.project_key()!=project:return chat.result(FAIL)
        anchor={"kind":"project_read","project":project}
        proof=learn_routine067.evidence(rows,hashes)
        if proof is not None:anchor["learn_routine067"]=proof
    else:
        answer,has_file,last=execute(chat.s.w,prepared)
        anchor={"kind":"project_read","project":chat.project_key()} if has_file else {"kind":"everyday059","context":last} if last else None
    return chat.result(answer,anchor=anchor)
