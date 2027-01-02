"""Exact adjacent unfulfilled-goal continuity. No model/tool/replay authority."""
import hashlib,json,re
from personal_memory import sensitive
from project_read import scrub
from natural_chat import fold,writing_followup

KEY="unmet_goal073"
KIND="interrupted_generation"
NEEDS="needs_design"
CHOICE="needs_choice"
STATUS="idle_status077"
DECISION="unmet_choice075"
DISCARDED="discarded"
CHOICES=("continue","discard")
SELECTED_NOTICE="Wybrano dalszy ciąg tego niezrealizowanego celu. Nie powstał model ani nie uruchomiono narzędzia."
DISCARDED_NOTICE="Zakończono niezrealizowany cel. Historia pozostała; niczego nie uruchomiono ani nie usunięto."
NOTICE='Nie powstał model 3D. Ten profil używa gotowych szablonów; ten model wymaga dalszego dopracowania. Możesz ręcznie ułożyć bryły i wymiary w lokalnym Warsztacie 3D (test); nie uruchamiam go bez nowego wyboru.'
MISSING="Nie mam potwierdzonego wykonania tego zadania. Podaj wprost, co mam kontynuować; niczego nie uruchomiłem."
ADVISORY_KIND="Czy chodzi Ci o przygotowanie modelu 3D? Doprecyzuj oczekiwany efekt. Nie uruchomiłem generatora."

# Generic continuation speech act with no new subject, not a task classifier.
_BARE=re.compile(r"^(?:(?:a|no|to|teraz|prosze|jeszcze|dobrze)[ ,]+){0,4}(?:dopracuj|kontynuuj|rozwin|popraw|sprobuj(?: ponownie| jeszcze raz)?|wznow|co dalej)(?: to)?$")

def continuation(text):
    if not isinstance(text,str) or not text.strip() or len(text)>120 or sensitive(text) or scrub(text)!=text:return False
    t=" ".join(fold(text).split()).rstrip(" .!?")
    return bool(_BARE.fullmatch(t)) or writing_followup(text,{"kind":"writing"})

def sha(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
def safe(s):return type(s) is str and 0<len(s)<=300 and not sensitive(s) and scrub(s)==s and all(ord(c)>=32 and not 0xd800<=ord(c)<=0xdfff for c in s)
def mark(project,text,root=None,depth=0,status=NEEDS):
    if not safe(text):return {"kind":KIND}
    return {"kind":KIND,KEY:{"project":project,"goal_sha":root or sha(text),"turn_sha":sha(text),"status":status,"depth":depth}}
def rows(chat):
    result=[]
    for role,content,reset,detail in chat.db.execute("SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 12").fetchall()[::-1]:
        try:a=json.loads(detail) if detail else None
        except (ValueError,TypeError):a=None
        result.append({"role":role,"content":content,"context_reset":reset,"anchor":a})
    return result
def explanation(text):
    if not isinstance(text,str):return None
    from dialogue059 import clarify_template
    return clarify_template(text,NOTICE)
def reference(text):return continuation(text) or bool(explanation(text))
def response(goal,text):
    prefix="Nadal chodzi o polecenie: „"+goal+"”. "
    note=explanation(text)
    return prefix+(note+" " if note else "")+NOTICE
def candidate(anchor,text):return type(anchor) is dict and KEY in anchor and reference(text)
# An explicit leading quoted antecedent can resolve its own demonstrative.
# This does not bypass new-topic routing or confer any authority from the quote.
def quoted_antecedent(anchor,text):
    if type(anchor) is not dict or KEY not in anchor or not safe(text):return False
    m=re.fullmatch(r'(["„“«][^"”»\n]{1,120}["”»])\s+to\s+(.+)',text.strip(),re.IGNORECASE)
    if not m or {"\"":"\"","„":"”","“":"”","«":"»"}.get(m[1][0])!=m[1][-1]:return False
    tail=m[2];t=fold(tail)
    if not tail.endswith("?") or tail.count("?")!=1 or any(c in tail for c in ";!") or not re.search(r"\b(?:co|jak|dlaczego|czemu|czy|gdzie|kiedy|ktory|ktora|ktore)\b",t):return False
    # A mixed request is not an independent explanatory question.
    from coding_goal_host068 import EXTERNAL
    if EXTERNAL.search(t):return False
    from conversation_failure070 import unresolved_reference
    return not unresolved_reference(m[1]+" "+tail)
def status_response(goal):
    from task_status067 import IDLE
    return IDLE+"\nOstatnie niezakończone polecenie: „"+goal+"”. Nie powstał model 3D. Niczego nie uruchomiłem."

def review_response(goal):
    return "Ostatnie niezakończone polecenie: „"+goal+"”. Nie powstał model 3D. Czy nowa wiadomość dotyczy tego zadania, czy rozpoczynamy inne? Niczego nie uruchomiłem."

def decided_marker(base,action):
    """Exact no-effect sidecar; immutable original receipt preserved."""
    if type(base) is not dict or set(base)!={"kind",KEY} or base.get("kind")!=KIND or type(base.get(KEY)) is not dict or base[KEY].get("status")!=CHOICE or action not in CHOICES:
        return None
    from goal_contract068 import digest
    return {**base,DECISION:{"version":1,"action":action,"receipt_sha":digest(base)}}

def verified_context(history,project):
    """Only exact adjacent no-output receipts. A decision only selects a referent."""
    if len(history)<2 or history[-1].get("context_reset"):return None
    latest=history[-1].get("anchor")
    if type(latest) is not dict or KEY not in latest:return None
    prior=latest[KEY]
    if type(prior) is not dict or set(prior)!={"project","goal_sha","turn_sha","status","depth"} or prior["status"] not in (NEEDS,CHOICE,STATUS) or prior["project"]!=project or type(prior["depth"]) is not int or not 0<=prior["depth"]<=4:return None
    depth=prior["depth"];root=prior["goal_sha"];chain=[];confirmed=[];last_action=None
    for i in range(depth+1):
        j=len(history)-2*(depth-i+1)
        if j<0:return None
        u,a=history[j:j+2]
        if u.get("role")!="user" or a.get("role")!="assistant" or u.get("context_reset") or a.get("context_reset") or not safe(u.get("content")):return None
        marker=a.get("anchor")
        status=marker.get(KEY,{}).get("status") if isinstance(marker,dict) and isinstance(marker.get(KEY),dict) else None
        if status not in (NEEDS,CHOICE,STATUS) or type(marker[KEY].get("depth")) is not int:return None
        base=mark(project,u["content"],root,i,status)
        action=None
        if marker!=base:
            side=marker.get(DECISION) if isinstance(marker,dict) else None
            if type(side) is not dict or type(side.get("version")) is not int or side.get("version")!=1 or side.get("action") not in CHOICES:return None
            action=side["action"]
            if marker!=decided_marker(base,action):return None
            if action=="discard" and i!=depth:return None
        if i==0:
            goal=u["content"]
            if status!=NEEDS or sha(goal)!=root or a.get("content")!=NOTICE:return None
        else:
            if status==NEEDS:
                if chain[-1]==CHOICE or not reference(u["content"]) or a.get("content")!=response(goal,u["content"]):return None
            elif status==STATUS:
                from task_status067 import request
                if chain[-1]!=NEEDS or not request(u["content"]) or a.get("content")!=status_response(goal):return None
            elif a.get("content")!=review_response(goal):return None
        if action=="continue":
            confirmed.append(u["content"])
            chain.append(NEEDS)
        elif action=="discard":chain.append(DISCARDED)
        else:chain.append(NEEDS if status==STATUS else status)
        last_action=action
    return {"goal":goal,"root":root,"depth":depth,"state":chain[-1],"confirmed":confirmed,"last_action":last_action,"current":history[-2]["content"]}

def verified_goal(history,project):
    context=verified_context(history,project)
    if context is None or context["state"]==DISCARDED:return None
    return context["goal"],context["root"],context["depth"],context["state"]

def decide(history,project,action):
    c=verified_context(history,project)
    if c is None or c["state"]!=CHOICE or c["last_action"] is not None:return None
    return decided_marker(history[-1]["anchor"],action)

def review(history,project,text):
    """Host adjudicated ambiguity only. Does not accept the correction or authorize execution."""
    if not safe(text):return None
    bound=verified_goal(history,project)
    if bound is None:return None
    goal,root,depth,status=bound
    return review_response(goal),mark(project,text,root,depth+1,CHOICE) if depth<4 else {"kind":KIND}

def resolve(history,project,text):
    if not reference(text):return None
    if not history or history[-1].get("context_reset"):
        return (MISSING,{"kind":KIND}) if continuation(text) else None
    if len(history)<2:return None
    latest=history[-1].get("anchor")
    if type(latest) is not dict or KEY not in latest:return None
    bound=verified_goal(history,project)
    if bound is None:return (MISSING,{"kind":KIND})
    goal,root,depth,status=bound
    if status==CHOICE:return review(history,project,text) or (MISSING,{"kind":KIND})
    return response(goal,text),mark(project,text,root,depth+1) if depth<4 else {"kind":KIND}
