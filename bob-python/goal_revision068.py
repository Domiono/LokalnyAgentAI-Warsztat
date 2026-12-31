"""One exact correction of current unverified local target; atomic scope+checkpoint revision.
No model, content reads in proposal, file writes, or prefix evidence mutation.
"""
import json,re,sqlite3
from pathlib import Path
from natural_chat import fold
from goal_contract068 import canonical,digest,valid_result
import goal_runner068 as lifecycle
from goal_read_runner068 import ChatStore
ACCEPT={"tak","tak sprawdz","tak, sprawdz","tak, popraw zakres","tak popraw zakres","wykonaj poprawiona kontrole"}
DECLINE={"nie","anuluj","nie, anuluj"}
KEY="revision068"
CANDIDATE="revision_candidate068"
P=r"[A-Za-z0-9_./-]{1,160}\.[A-Za-z0-9]{1,8}"
PREFIX=r"(?:nie o to chodzi[łl]o|nie ten plik|to nie ten plik)"
READ=r"(?:sprawd[źz]|odczytaj)"
BAD="Nie zmieniłem poprzedniego planu. Mogę zamienić tylko jeden niepotwierdzony plik na inny tego samego formatu; wcześniejsze potwierdzone kroki zostają."
STALE="Nie potwierdziłem aktualnej poprawki zakresu. Poprzedni zapis planu pozostał bez zmian; niczego nie odczytałem."
def norm(t):return " ".join(fold(t).split()).rstrip(" .!?") if isinstance(t,str) else ""
def looks(t):
    return isinstance(t,str) and bool(re.match(r"^(?:nie o to chodzilo|nie ten plik|to nie ten plik|chodzi(?:lo)? mi o plik|mialem na mysli plik|zamiast\b)|^sprawdz(?: plik)? .+ zamiast\b",norm(t)))
def parse(text):
    if not isinstance(text,str) or len(text)>400:return None
    t=text.strip().rstrip(".!?")
    pfx=rf"(?:{PREFIX}[:, ]+)?"
    m=re.fullmatch(rf"{pfx}{READ} (?:plik )?({P}) zamiast (?:pliku )?({P})",t,re.I)
    if m:return m[2],m[1]
    m=re.fullmatch(rf"{pfx}zamiast (?:pliku )?({P})[, ]+{READ} (?:plik )?({P})",t,re.I)
    if m:return m[1],m[2]
    m=re.fullmatch(rf"{PREFIX}[:, ]+(?:{READ} (?:plik )?|zr[oó]b to dla (?:pliku )?)({P})",t,re.I)
    if m:return None,m[1]
    m=re.fullmatch(rf"(?:chodzi(?:[łl]o)? mi o plik|mia[łl]em na my[śs]li plik) ({P})",t,re.I)
    return (None,m[1]) if m else None

def proof(g,plan,row):
    if row["phase"]!="blocked" or row["reason"]!="unverified" or not 1<=row["next"]<len(plan["steps"]) or row["attempts"]>=lifecycle.MAX_ATTEMPTS:return False
    if row["goal_sha"]!=plan["goal_sha"] or row["project"]!=plan["project"] or row["plan_sha"]!=plan["plan_sha"] or row["ids"]!=[d["id"] for d in plan["steps"]]:return False
    for d,item in zip(plan["steps"],row["reports"]):
        result=item["result"];report=result["message"]
        if not valid_result(d,result) or g.verified_report(report,d["tool"],d["args"]["path"])[0]!="returned" or not g.verified_expected(d,report) or result["evidence"]!={"report_sha":digest(report),"step_sha":digest(d),"scope":"bounded_tool_report"} or g.sensitive(report) or g.scrub(report)!=report:return False
    return True

def prepare(chat,a,text):
    import goal_flow068 as g
    try:
        if not isinstance(a,dict) or a.get("project")!=chat.project_key() or a.get("goal_flow068") is not True or a.get("phase068") not in ("paused","revision_confirm") or not g.valid_text(text):return None
        parsed=parse(text)
        if not parsed:return None
        scope=g.stored_scope(chat)
        if not scope or scope.get("source068")!=a.get("source068") or scope.get("plan_sha068")!=a.get("plan_sha068") or any(k in scope for k in (KEY,"overrides068",g.AUTO_FIELD,"reuse_record068")):return None
        restored=g.restore(chat,scope)
        if not restored:return None
        goal,targets=restored
        if goal.mode not in ("health","dimensions","metadata","structure","audio","hash") or goal.expected or not goal.targets or tuple(targets)!=tuple(goal.targets):return None
        spec=g.candidates(goal,targets)
        if spec is None:return None
        steps=[g.Step(kind,p,p) for kind,p in spec]
        old=g.typed_plan(chat,scope["source068"],steps);row=lifecycle.load(ChatStore(chat))
        if not row or scope["plan_sha068"]!=old["plan_sha"] or not proof(g,old,row):return None
        failing=steps[row["next"]].requested
        requested,new=parsed
        if requested is not None and requested!=failing:return None
        if any(s.requested==failing for s in steps[:row["next"]]) or not g.lexical_path(new) or Path(new).suffix.lower()!=Path(failing).suffix.lower() or any(new.casefold()==p.casefold() for p in targets):return None
        # Exact new path metadata access only; no bytes read.
        g.safe_path(chat.s.w.root,new)
        revised=[g.Step(s.kind,s.requested,new if s.requested==failing else s.path,s.expected) for s in steps]
        plan=g.typed_plan(chat,scope["source068"],revised)
        if len(plan["steps"])!=len(old["steps"]) or plan["steps"][:row["next"]]!=old["steps"][:row["next"]]:return None
        packet={"old":failing,"new":new,"request_sha":g.sha(text),"checkpoint_sha":digest(row),"scope_sha":digest(scope),"prefix":row["next"]}
        return packet,scope,row,goal,targets,revised,plan
    except (ValueError,OSError,TypeError,KeyError,IndexError,sqlite3.Error):return None

def propose(chat,a,text):
    import goal_flow068 as g
    prepared=prepare(chat,a,text)
    chat.add("user",text if g.valid_text(text) else "[Pominięto prywatny cel]")
    if not prepared:return chat.result(BAD,anchor=a)
    p=prepared[0]
    return chat.result(f"Zastąpię tylko niepotwierdzony plik {p['old']} plikiem {p['new']}. Zachowam {p['prefix']} wcześniej potwierdzonych wyników z chwili ich odczytu. Wykonać poprawioną kontrolę? Niczego jeszcze nie odczytałem.",anchor={**a,"phase068":"revision_confirm",CANDIDATE:p})

def pair_override(chat,detail,targets):
    import goal_flow068 as g
    if not isinstance(detail,dict) or set(detail)!={"old","new","request_sha","confirm_sha","prefix"}:return None
    old,new=detail["old"],detail["new"]
    req=g.source_text(chat,detail["request_sha"]);confirm=g.source_text(chat,detail["confirm_sha"])
    parsed=parse(req)
    if not g.valid_text(req) or not parsed or parsed[0] not in (None,old) or parsed[1]!=new or norm(confirm) not in ACCEPT or type(detail["prefix"])!=int or not 1<=detail["prefix"]<g.MAX_STEPS or old not in targets or any(new.casefold()==p.casefold() for p in targets) or not g.lexical_path(new) or Path(old).suffix.lower()!=Path(new).suffix.lower():return None
    return {old:new}

def atomic_replace(chat,oldscope,oldrow,newscope,newrow):
    import goal_flow068 as g
    a,b=canonical(newscope),canonical(newrow)
    if len(a.encode())>16000 or len(b.encode())>lifecycle.MAX_STATE:return False
    db=chat.db
    if db.in_transaction:return False
    try:
        db.execute("BEGIN IMMEDIATE")
        def read(k):
            row=db.execute("SELECT value FROM chat_options WHERE name=?",(k,)).fetchone()
            return json.loads(row[0]) if row else None
        if read(g.SCOPE_KEY)!=oldscope or read(lifecycle.KEY)!=oldrow:raise ValueError("stale")
        if db.execute("UPDATE chat_options SET value=? WHERE name=?",(a,g.SCOPE_KEY)).rowcount!=1 or db.execute("UPDATE chat_options SET value=? WHERE name=?",(b,lifecycle.KEY)).rowcount!=1:raise ValueError("write")
        db.commit();return True
    except (ValueError,TypeError,sqlite3.Error):
        db.rollback();return False

def confirm(chat,a,text,progress):
    import goal_flow068 as g
    detail=a.get(CANDIDATE)
    raw=g.source_text(chat,detail.get("request_sha")) if isinstance(detail,dict) else None
    prepared=prepare(chat,a,raw) if raw else None
    chat.add("user",text)
    if not prepared or prepared[0]!=detail:return chat.result(STALE)
    p,scope,row,goal,targets,steps,plan=prepared
    fields={k:scope[k] for k in ("metric_source068","target_source068") if k in scope}
    fields[KEY]={"old":p["old"],"new":p["new"],"request_sha":p["request_sha"],"confirm_sha":g.sha(text),"prefix":p["prefix"]}
    new_scope={**scope,**fields,"plan_sha068":plan["plan_sha"]}
    new_row={**row,"plan_sha":plan["plan_sha"]}
    if chat.project_key()!=scope["project"] or not atomic_replace(chat,scope,row,new_scope,new_row):return chat.result(STALE)
    return g.execute(chat,scope["source068"],steps,fields,progress,resume=True)
