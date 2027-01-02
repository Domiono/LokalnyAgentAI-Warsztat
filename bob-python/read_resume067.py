"""Resume actual prior local read context, never rerun a historical command."""
import hashlib,json,re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import clean_part
import plan_step067 as plans
import measurement_follow067 as measures
import readonly_follow065 as legacy
import project_context059 as localtext
import read_correction066 as correction
import artifact_intent065 as artifact
import task_status067 as status
import pending_control066 as pending
MISSING="Nie widzę potwierdzonego pasującego lokalnego odczytu w bieżącej rozmowie i projekcie."
RESTORED="Przywrócony zapisany odczyt (bez ponownego otwierania pliku):\n"
PICK="Wybierz numer z właśnie pokazanej listy lokalnych odczytów. Nie powtarzam odczytu automatycznie."
def request(text):
    if not isinstance(text,str) or len(text)>200:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if t in ("pokaz ostatnie lokalne odczyty","pokaz ostatnie odczyty","pokaz historie lokalnych odczytow","do jakich lokalnych odczytow mozemy wrocic"):return ("list",None)
    if re.fullmatch(r"(?:wroc|powroc) do (?:ostatniego|poprzedniego) (?:lokalnego )?(?:odczytu|sprawdzania pliku)",t):return ("latest",None)
    if re.fullmatch(r"(?:wroc|powroc) do (?:ostatniego|poprzedniego) (?:lokalnego )?planu odczytow",t):return ("latest","plan")
    if re.fullmatch(r"(?:wroc|powroc) do (?:ostatniego|poprzedniego) pomiaru(?: pliku)?",t):return ("latest","measure")
    m=re.fullmatch(r"(?:wroc do|wybierz|przywroc) (?:odczytu|odczyt)(?: nr)? ([1-5])",t)
    return ("pick",int(m[1])) if m else None

def path_ok(path):
    return isinstance(path,str) and 1<=len(path)<=400 and "\\" not in path and ":" not in path and not any(ord(c)<32 or ord(c)==127 for c in path) and all(clean_part(p) for p in path.split("/")) and not sensitive(path) and scrub(path)==path

def key(answer,a):
    return hashlib.sha256((answer+"\0"+json.dumps(a,ensure_ascii=False,sort_keys=True,separators=(",",":"))).encode()).hexdigest()

def completed_goal(chat,a):
    """Historical display only; never restore a live tool authority anchor."""
    import goal_flow068 as goal
    if a.get("kind")!="project_read" or a.get("goal_flow068") is not True or a.get("phase068")!="done":return None
    n=a.get("step_count068")
    if type(n) is not int or not 1<=n<=goal.MAX_STEPS or type(a.get("verified_count068")) is not int or a["verified_count068"]!=n:return None
    evidence=goal.saved_evidence(chat,a)
    if not evidence:return None
    steps,reports=evidence
    if len(steps)!=n or len(reports)!=n or not all(path_ok(step.path) for step in steps):return None
    # Rebuild from validated durable reports, not the old assistant prose.
    paths=list(dict.fromkeys(step.path for step in steps))
    label="Zapisany plan lokalny ("+str(n)+" kroków): "+", ".join(paths)
    lines=[f"{i}. {step.path} — {goal.LABELS[step.kind]} [historyczny odczyt]:\n{report}" for i,(step,report) in enumerate(zip(steps,reports),1)]
    text="Zachowane wyniki lokalnego planu: "+str(n)+"/"+str(n)+" odczytów. To dane z wcześniejszej kontroli, nie potwierdzenie obecnego stanu plików.\n"+"\n".join(lines)+"\n"+goal.GAP
    if len(text)>8000-len(RESTORED) or sensitive(text) or scrub(text)!=text:return None
    # No project_read/goal anchor: historical display cannot reactivate a plan,
    # saved workflow, output or artifact. Explicit existing Wznów plan is separate.
    keep={"kind":"local_chat_history","read_resume_goal078":a["plan_sha068"]}
    return "plan",label,text,keep

def candidate(chat,answer,a,user):
    if not isinstance(a,dict) or a.get("project")!=chat.project_key() or not isinstance(answer,str) or not 1<=len(answer)<=8000-len(RESTORED) or sensitive(answer) or scrub(answer)!=answer:return None
    if a.get("status_only067") or answer.startswith((RESTORED,status.IDLE,pending.STATUS,"Zachowano wynik narzędzia projektu.","Potwierdzone teraz:")):return None
    if a.get("kind")=="read_correction066":
        if not measures.source_text(chat,a.get("source")):return None
        p=correction.parse(a.get("command",""))
        if p and not p[2] and all(path_ok(args[0]) for _,args in p[1]):
            paths={args[0] for _,args in p[1]}
            if len(paths)==1:return "measure","Skorygowany odczyt pliku "+next(iter(paths)),a
        return None
    if a.get("kind")!="project_read" or a.get("file_health_choice067"):return None
    if a.get("plan_step067") is True:
        steps=plans.previous(chat,a)
        if answer.startswith("Wyniki kolejnych lokalnych odczytów:") and steps and all(path_ok(args[0]) for _,ops,_ in steps for _,args in ops):return "plan",f"Plan lokalnych odczytów ({len(steps)} kroków)",a
        return None
    if a.get("measurement_source067"):
        marker=measures.validated_marker(chat,a)
        if marker:
            origin=measures.parse_source(measures.source_text(chat,marker["measurement_source067"]))
            if origin and path_ok(origin[0]):
                return "measure","Pomiar ("+", ".join(artifact.LABELS[k] for k in marker["measurement_kinds067"])+") — pierwotnie "+origin[0],a
        return None
    command=a.get("readonly_follow065",user)
    parsed=legacy.parse(command)
    if parsed and path_ok(parsed[1][0]):return "measure","Odczyt pliku "+parsed[1][0],{**a,"readonly_follow065":command}
    p=measures.parse_source(user)
    if p and not p[2] and path_ok(p[0]):
        return "measure","Pomiar pliku "+p[0],{**a,"measurement_source067":measures.digest(user),"measurement_kinds067":list(p[1]),"measurement_choice067":""}
    if a.get("scope")=="local_text059" and localtext._has_selection(a) and path_ok(a.get("path")):
        return "text",f"Fragment {a['path']}, wiersze {a['first']}–{a['last']}",a
    return None

def available(chat):
    floor=chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
    rows=chat.db.execute("SELECT m.role,m.content,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id WHERE m.id>? ORDER BY m.id DESC LIMIT 40",(floor,)).fetchall()[::-1]
    result=[];seen=set()
    for i in range(len(rows)-1,0,-1):
        role,answer,raw=rows[i];prior,user,_=rows[i-1]
        if role!="assistant" or prior!="user" or not raw:continue
        try:
            a=json.loads(raw)
            if isinstance(a,dict) and a.get("goal_flow068") is True:
                modern=completed_goal(chat,a)
                if not modern:continue
                kind,label,answer,kept=modern
            else:
                found=candidate(chat,answer,a,user)
                if not found:continue
                kind,label,kept=found
            k=key(answer,kept)
        except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError):continue
        if k not in seen:seen.add(k);result.append((k,kind,label,answer,kept))
    return result

def handle(chat,text,cmd,a):
    rows=available(chat);mode,value=cmd
    chat.add("user",text)
    if mode=="list":
        if not rows:return chat.result(MISSING)
        rows=rows[:5]
        return chat.result("Zachowane lokalne odczyty (bez ponownego otwierania plików):\n"+"\n".join(f"{i}. {label}" for i,(_,_,label,_,_) in enumerate(rows,1))+"\nNapisz „Wróć do odczytu 1” lub podaj inny numer z listy.",anchor={"kind":"local_chat_history","read_resume_choices067":[r[0] for r in rows]})
    if mode=="pick":
        keys=a.get("read_resume_choices067") if isinstance(a,dict) and a.get("kind")=="local_chat_history" else None
        if not isinstance(keys,list) or not 1<=value<=len(keys)<=5:return chat.result(PICK)
        found=next((r for r in rows if r[0]==keys[value-1]),None)
    else:found=next((r for r in rows if value is None or r[1]==value),None)
    if found is None:return chat.result(MISSING if mode=="latest" else PICK)
    # The exact prior output, with original scope and no claim that its
    # source file is still unchanged. A future tool must revalidate normally.
    return chat.result(RESTORED+found[3],anchor=found[4])
