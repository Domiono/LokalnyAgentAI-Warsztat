"""Reopen bounded prior ordinary conversation by topic, with explicit ambiguity handling."""
import re,json,hashlib
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from text_extract065 import words
from text_workshop065 import valid
MISSING="Nie widzę pasującej zwykłej rozmowy w zachowanej historii. Nie sięgam poza jej granicę ani do poprzedniego kontekstu."
HOLD="Nie potwierdziłem tego wyboru w bieżącej historii. Wskaż temat ponownie."
def request(text,a):
    if not isinstance(text,str) or len(text)>160:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=re.fullmatch(r"(?:wrocmy do (?:rozmowy o|tematu)|wroc do rozmowy o|przypomnij (?:mi )?(?:rozmowe o|co mowilismy o)) (.{3,80})",t)
    if m and not sensitive(m[1]):return ("topic",m[1])
    if not isinstance(a,dict):return None
    if a.get("kind")=="topic_choices065":
        m=re.fullmatch(r"(?:wybieram |temat )?([1-3])",t)
        if m:return ("choice",int(m[1]))
    if a.get("kind")=="topic_recall065" and t in ("otworz przypomniany tekst","wroc do przypomnianego tekstu"):return ("open",None)
    return None
def digest(user,answer,kind):return hashlib.sha256((kind+"\0"+user+"\0"+answer).encode()).hexdigest()
def pairs(chat):
    from chat_agent import intent
    floor=chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
    rows=chat.db.execute("SELECT m.role,m.content,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id WHERE m.id>? ORDER BY m.id DESC LIMIT 40",(floor,)).fetchall()[::-1]
    result=[]
    for i in range(1,len(rows)):
        role,answer,raw=rows[i];prior,user,_=rows[i-1]
        if role!="assistant" or prior!="user" or not valid(answer) or not valid(user):continue
        try:a=json.loads(raw) if raw else {}
        except (ValueError,TypeError,RecursionError):continue
        if not isinstance(a,dict):continue
        kind=a.get("kind","conversation")
        if kind not in ("writing","conversation"):continue
        # A plain assistant result is eligible only when its originating
        # request was plain conversation; no tool/patch replay.
        if kind=="conversation" and intent(user)!="chat":continue
        result.append((digest(user,answer,kind),user,answer,kind,a))
    return list(reversed(result))
def select(rows,query):
    wanted=words(query)
    if not wanted or len(wanted)>8:return []
    matches=[]
    for r in rows:
        _,user,answer,_,_=r
        if wanted<=words(user+" "+answer):
            score=len(wanted&words(user));matches.append((score,r))
    if not matches:return []
    top=max(score for score,_ in matches);seen=set();out=[]
    for score,r in matches:
        if score==top and r[0] not in seen:
            seen.add(r[0]);out.append(r)
            if len(out)==3:break
    return out
def render_selected(chat,r):
    key,user,answer,kind,_=r
    question=user[:800]+("…" if len(user)>800 else "")
    return chat.result("Przywołana wcześniejsza rozmowa (nie nowe sprawdzenie):\nTy: "+question+"\nBob: "+answer+("\nJeśli chcesz edytować dokładnie ten tekst, napisz „Otwórz przypomniany tekst”." if kind=="writing" else ""),anchor={"kind":"topic_recall065","pair_digest065":key})
def handle(chat,text,cmd,a):
    rows=pairs(chat);mode,value=cmd
    selected=None
    if mode=="topic":matches=select(rows,value)
    elif mode=="choice":
        keys=a.get("choices065") if isinstance(a,dict) else None
        if isinstance(keys,list) and 1<=value<=len(keys)<=3 and all(isinstance(k,str) and re.fullmatch(r"[a-f0-9]{64}",k) for k in keys):
            selected=next((r for r in rows if r[0]==keys[value-1]),None)
    else:
        key=a.get("pair_digest065") if isinstance(a,dict) else None
        selected=next((r for r in rows if r[0]==key and r[3]=="writing"),None)
    chat.add("user",text)
    if mode=="topic":
        if not matches:return chat.result(MISSING)
        if len(matches)==1:return render_selected(chat,matches[0])
        labels=[str(i+1)+". "+" ".join(r[1].split())[:120]+("…" if len(r[1])>120 else "") for i,r in enumerate(matches)]
        return chat.result("Znalazłem kilka rozmów o tym temacie. Wybierz numer wcześniejszej rozmowy:\n"+"\n".join(labels),anchor={"kind":"topic_choices065","choices065":[r[0] for r in matches]})
    if selected is None:return chat.result(HOLD)
    if mode=="open":return chat.result(selected[2],anchor=selected[4])
    return render_selected(chat,selected)
