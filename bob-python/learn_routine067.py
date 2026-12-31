"""Learn an explicitly selected, immediately completed local multi-read plan."""
import re, json, sqlite3
import project_routines065 as routines, routine_baseline065 as baseline
import readonly_batch065 as batch
from natural_chat import fold
from agent import digest
BAD="Nie zapamiętałem planu. Bezpośrednio wcześniej musi być kompletny plan co najmniej dwóch lokalnych odczytów w tym samym projekcie, a jego wyniki nadal muszą się zgadzać."

def request(text):
    if not isinstance(text,str) or len(text)>160:return None
    t=text.strip().rstrip(".!?")
    m=re.fullmatch(r"(?iu)(?:zapamiętaj|zapamietaj|zapisz) (?:ten|ostatni) plan jako\s+(.{1,40})",t)
    return routines.key(m[1]) and " ".join(m[1].split()) if m else None

def eligible(rows):
    try:
        prepared=routines.checked_plan(list(rows))
        if any(kind=="everyday" or kind=="hash" and args[1] is not None for kind,args,_ in prepared):return None
        return prepared
    except (ValueError,TypeError,IndexError):return None

def observe(w,rows):
    prepared=eligible(rows)
    if prepared is None:return None,None
    observations=baseline.observe(w,prepared)
    # This is the actual result of executing each existing read adapter once.
    answer="Wyniki planu lokalnych odczytów:\n"+"\n".join(f"{i}. {out if out is not None else batch.FAIL}" for i,_,_,out in observations)+baseline.SUFFIX
    hashes=[sha for _,_,sha,_ in observations]
    return answer,hashes if len(hashes)==len(rows) and all(hashes) else None

def evidence(rows,hashes):
    if hashes is None:return None
    return {"steps":list(rows),"hashes":hashes,"definition":baseline.fingerprint(list(rows))}

def handle(chat,text,name,prior):
    chat.add("user",text)
    try:
        project=chat.project_key()
        if not isinstance(prior,dict) or prior.get("kind")!="project_read" or prior.get("project")!=project or not routines.valid(name):raise ValueError(BAD)
        proof=prior.get("learn_routine067")
        if type(proof) is not dict or set(proof)!={"steps","hashes","definition"}:raise ValueError(BAD)
        rows=proof["steps"];hashes=proof["hashes"]
        if type(rows) is not list or type(hashes) is not list or len(rows)!=len(hashes) or any(type(h) is not str or not routines.SHA.fullmatch(h) for h in hashes):raise ValueError(BAD)
        if proof["definition"]!=baseline.fingerprint(rows) or eligible(rows) is None:raise ValueError(BAD)
        raw=routines.stored(chat);message,new,plan=routines.apply(raw,project,("save",name,rows))
        if new is None:return chat.result(message,anchor={"kind":"local_chat_history"})
        _,live=observe(chat.s.w,rows)
        if live!=hashes or chat.project_key()!=project or routines.stored(chat)!=raw:raise ValueError(BAD)
        with chat.db:
            chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(routines.KEY,"{}"))
            if chat.db.execute("UPDATE chat_options SET value=? WHERE name=? AND value=?",(new,routines.KEY,raw)).rowcount!=1:raise ValueError(BAD)
        return chat.result("Zapamiętałem sprawdzony plan jako rutynę "+name+": "+str(len(rows))+" kompletnych odczytów. W przyszłości napisz „Uruchom rutynę "+name+"”. Nie zapisuję wyników w rutynie; odczyt wykona się tylko na polecenie.",anchor={"kind":"local_chat_history"})
    except (ValueError,OSError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return chat.result(BAD,anchor={"kind":"local_chat_history"})
