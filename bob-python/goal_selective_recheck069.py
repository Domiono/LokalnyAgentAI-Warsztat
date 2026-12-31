"""Fresh read of an explicit subset of the last verified complete local plan."""
import re
from natural_chat import fold
from project_read import scrub
from personal_memory import sensitive
import goal_runner068 as lifecycle
import goal_contract068 as contract
import goal_recheck069 as recheck
from goal_conclusion068 import interpret
KEY="goal_selective_recheck069"
HOLD="Nie potwierdziłem dokładnego zakresu wybranych pomiarów albo zapisanej poprzedniej kontroli. Nie wykonuję innych odczytów."
NONE="W poprzednich ograniczonych pomiarach nie potwierdziłem obsługiwanych ostrzeżeń do ponownej kontroli. To nie dowodzi braku problemów. Nie odczytałem plików."
LEAD=re.compile(r"^(?:(?:a |to |prosze )?(?:sprawdz|zweryfikuj|odczytaj) (?:ponownie|jeszcze raz)|(?:a |to |prosze )?powtorz(?: odczyty| pomiary)?)(?: tylko| jedynie)\s+")
WARNINGS={"pliki z problemami","pliki z bledami","bledne pliki","pliki z ostrzezeniami","pliki w ktorych wykryles problemy","pliki, w ktorych wykryles problemy","pliki, w ktorych wykryles bledy","pliki w ktorych wykryles bledy"}
def looks(text):return isinstance(text,str) and LEAD.match(" ".join(fold(text).split())) is not None
def parse(text):
    import goal_flow068 as g
    if not looks(text) or len(text)>800 or not g.valid_text(text):return None
    raw=" ".join(text.split()).rstrip(" .!?");m=LEAD.match(fold(raw))
    if not m or fold(raw[:m.end()]).strip()!=fold(raw)[:m.end()].strip():return None
    body=raw[m.end():];norm=fold(body)
    if norm in WARNINGS:return ("warning",())
    if norm in ("ostrzezenia","wykryte ostrzezenia","pomiary z ostrzezeniami"):return ("warning_steps",())
    body=re.sub(r"(?iu)^(?:pomiary|odczyty|plik|pliki|pomiar|odczyt)(?: (?:pliku|plikow|plików|dla))? ","",body)
    targets=tuple(re.split(r"(?iu)\s*(?:,\s*|\s+(?:i|oraz)\s+)",body))
    if not 1<=len(targets)<=6 or len(set(targets))!=len(targets) or not all(g.lexical_path(x) for x in targets):return None
    return ("paths",targets)
def indices(req,steps,reports):
    mode,targets=req
    if len(steps)!=len(reports):return None
    if mode=="paths":
        if not set(targets)<={s.path for s in steps}:return None
        return [i for i,s in enumerate(steps) if s.path in targets]
    warnings=[i for i,(s,r) in enumerate(zip(steps,reports)) if interpret(s.kind,s.path,r)[0]>0]
    if mode=="warning_steps":return warnings
    paths={steps[i].path for i in warnings}
    return [i for i,s in enumerate(steps) if s.path in paths]
def prior(chat,a):
    import goal_flow068 as g
    if isinstance(a,dict) and a.get("kind")==KEY:
        if evidence(chat,a) is None:return None
        sc=g.stored_scope(chat);cp=lifecycle.load(g.ChatStore(chat))
        return {**sc,"phase068":"done","verified_count068":cp["next"],"step_count068":len(cp["ids"])}
    return a if isinstance(a,dict) and a.get("phase068")=="done" else None
def message(steps,old,reports):
    changed=sum(x!=y for x,y in zip(old,reports))
    text=f"Ponowna kontrola wybranego zakresu: {len(reports)}/{len(steps)} potwierdzonych odczytów. Różne raporty: {changed}."
    import goal_flow068 as g
    for i,(s,r) in enumerate(zip(steps,reports),1):
        text+=f"\n{i}. {s.path} — {g.LABELS[s.kind]} [{'wynik bez różnicy' if r==old[i-1] else 'wynik różny'}]:\n{r}"
    if len(reports)<len(steps):text+="\nPozostałe wybrane kroki niepotwierdzone: "+", ".join(s.path+" ("+s.kind+")" for s in steps[len(reports):])+"."
    return text+"\nPonowiłem tylko wybrane pomiary lokalne. Nie zmieniłem plików. Pełny poprzedni plan zachowałem jako historyczny; możesz go odzyskać poleceniem „Wznów plan”."
def validated(d,r):
    import goal_flow068 as g
    text=r["message"]
    return contract.valid_result(d,r) and g.verified_report(text,d["tool"],d["args"]["path"])[0]=="returned" and g.verified_expected(d,text) and r["evidence"]=={"scope":"bounded_tool_report","report_sha":contract.digest(text),"step_sha":contract.digest(d)} and not sensitive(text) and scrub(text)==text
def evidence(chat,a):
    import goal_flow068 as g
    try:
        if not isinstance(a,dict) or a.get("kind")!=KEY or a.get("project")!=chat.project_key() or set(a)!={"kind","project","source","prior_sha","row"}:return None
        sc=g.stored_scope(chat);store=g.ChatStore(chat);cp=lifecycle.load(store)
        if cp["phase"]!="done" or contract.digest(store.load())!=a["prior_sha"]:return None
        previous={**sc,"phase068":"done","verified_count068":cp["next"],"step_count068":len(cp["ids"])}
        base=g.saved_evidence(chat,previous)
        raw=g.source_text(chat,a["source"]);req=parse(raw)
        if not base or not req:return None
        ix=indices(req,*base)
        if not ix:return None
        steps=[base[0][i] for i in ix];plan=g.typed_plan(chat,a["source"],steps);mem=recheck.Temporary();mem.save(contract.canonical(a["row"]));row=lifecycle.load(mem)
        if any(row[k]!=plan[k] for k in ("project","goal_sha","plan_sha")) or row["ids"]!=[d["id"] for d in plan["steps"]]:return None
        reports=[]
        for d,item in zip(plan["steps"],row["reports"]):
            if not validated(d,item["result"]):return None
            reports.append(item["result"]["message"])
        if not reports:return None
        return steps,reports
    except (ValueError,TypeError,KeyError,AttributeError,OSError,RecursionError):return None
def run(chat,text,a,progress):
    import goal_flow068 as g
    import research_stop059
    try:
        req=parse(text);previous=prior(chat,a)
        if not req or previous is None:return chat.result(HOLD,anchor=a)
        base=g.saved_evidence(chat,previous)
        if not base:return chat.result(HOLD)
        ix=indices(req,*base)
        if ix is None:return chat.result(HOLD,anchor=a)
        if not ix:return chat.result(NONE,anchor=a)
        steps=[base[0][i] for i in ix];old=[base[1][i] for i in ix]
        scope=g.stored_scope(chat);durable=g.ChatStore(chat);old_raw=durable.load();project=chat.project_key()
        def same():return chat.project_key()==project and g.stored_scope(chat)==scope and durable.load()==old_raw
        for s in steps:g.safe_path(chat.s.w.root,s.path)
        if not same() or g.saved_evidence(chat,previous)!=base:return chat.result(HOLD)
        source=g.sha(text);plan=g.typed_plan(chat,source,steps);mem=recheck.Temporary();observed={}
        def adapter(d):
            i=int(d["id"][1:])-1;s=steps[i]
            if d!=plan["steps"][i] or not same():raise ValueError("scope")
            g.safe_path(chat.s.w.root,s.path)
            raw=g.legacy_plan.step_report(chat,("",[(s.kind,s.slots)],None))
            outcome,report=g.verified_report(raw,s.kind,s.path)
            if sensitive(report) or scrub(report)!=report:outcome,report="inconclusive","Nie potwierdziłem bezpiecznego ograniczonego raportu."
            r=contract.step_result(d,"verified" if outcome=="returned" else outcome,{"scope":"bounded_tool_report","report_sha":contract.digest(report),"step_sha":contract.digest(d)},report)
            observed[d["id"]]=r
            return r
        with research_stop059.local_goal_window068() as cancelled:
            row=lifecycle.run(plan,mem,adapter,lambda d,r: same() and observed.get(d["id"])==r and validated(d,r),validate_plan=contract.valid_plan,validate_result=contract.valid_result,cancelled=cancelled,progress=lambda i,n:progress(f"Sprawdzam wybrany krok {i}/{n}: {steps[i-1].path}") if progress else None)
        if not same() or g.saved_evidence(chat,previous)!=base:return chat.result(HOLD)
        reports=[item["result"]["message"] for item in row["reports"]]
        if not reports:return chat.result(HOLD+" Pełny poprzedni plan pozostaje historyczny.",anchor=a)
        marker={"kind":KEY,"project":project,"source":source,"prior_sha":contract.digest(old_raw),"row":row}
        if evidence(chat,marker)!=(steps,reports):return chat.result(HOLD)
        return chat.result(message(steps,old,reports),anchor=marker)
    except (ValueError,TypeError,KeyError,AttributeError,OSError,RecursionError):return chat.result(HOLD,anchor=a)
