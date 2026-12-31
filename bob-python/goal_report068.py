"""Printable local audit report from exact saved goal evidence, not transcript.

Static escaped HTML, no network/script/content reread. The report snapshot is
bound to the saved historical plan and exact evidence. Download is a separate
user action; no project file is overwritten or silently uploaded.
"""
import hashlib,html,re
from goal_contract068 import digest
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from goal_conclusion068 import interpret
from artifact_intent065 import LABELS
KEY="goal_report068";VERSION=1;LIMIT=48000
HOLD="Nie potwierdziłem zapisanego zakresu i wyników poprzedniej kontroli. Nie przygotowałem raportu z niezweryfikowanej rozmowy."
MIXED="Mogę przygotować lokalny raport HTML do druku i pobrania. Nie wysyłam go, nie publikuję ani nie zapisuję w innym miejscu bez Twojego wyboru."
REQUEST=re.compile(r"(?:a |to |no to |prosze )?(?:(?:zrob|przygotuj|utworz|zapisz|daj|wygeneruj) (?:mi )?(?:z tego |z tych wynikow |z tych pomiarow |z poprzedniej kontroli )?(?:gotowy )?raport(?: (?:z tego|z wynikow|z tych wynikow|z tych pomiarow|z kontroli|z poprzedniej kontroli))?(?: (?:do druku|jako html|html|jako plik(?: html)?|do pobrania))?|(?:podsumuj|zbierz) (?:te )?wyniki w raporcie(?: do druku)?|(?:zrob|przygotuj) dokument z (?:tych|poprzednich) wynikow(?: do druku)?|(?:zapisz|eksportuj|pobierz|przygotuj) (?:te )?wyniki jako raport(?: html| do druku)?)")
LEAD=re.compile(r"^(?:a |to |no to |prosze )?(?:(?:zrob|przygotuj|utworz|zapisz|daj|wygeneruj) (?:mi )?(?:z tego |z tych wynikow |z tych pomiarow |z poprzedniej kontroli )?(?:gotowy )?raport|(?:podsumuj|zbierz) (?:te )?wyniki w raporcie|(?:zrob|przygotuj) dokument z (?:tych|poprzednich) wynikow|(?:zapisz|eksportuj|pobierz|przygotuj) (?:te )?wyniki jako raport)\b")
EXTRA=re.compile(r"\b(?:i|oraz|potem|nastepnie)\b|\b(?:wyslij\w*|udostepnij\w*|opublikuj\w*|przeslij\w*|github\w*|nadpisz\w*|usun\w*|zapisz\w* w|na dysku|w projekcie|w folderze|pdf)\b")
HEADER='''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"><title>Raport z kontroli lokalnej | Bob AI</title><style>
:root{color-scheme:light;--ink:#182f39;--muted:#526773;--line:#cbd9dc;--teal:#086f72;--warn:#7a3d08;--paper:#fff}*{box-sizing:border-box}body{margin:0;background:#edf3f3;color:var(--ink);font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif}main{max-width:900px;margin:32px auto;background:var(--paper);padding:36px 40px;border-radius:12px;border:1px solid var(--line)}header{border-bottom:3px solid var(--teal);padding-bottom:18px}.tag{color:var(--teal);font-weight:750;letter-spacing:.08em;font-size:12px;text-transform:uppercase}h1{font-size:30px;line-height:1.15;margin:7px 0 10px}h2{font-size:19px;margin:27px 0 10px}h3{font-size:16px;margin:0 0 8px}p{margin:8px 0}.muted{color:var(--muted)}.numbers{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:22px 0}.number{background:#edf6f5;border:1px solid var(--line);border-radius:8px;padding:12px 14px}.number strong{font-size:28px;display:block;color:var(--teal)}.warning{border-left:4px solid #b66b21;background:#fff7ef;padding:12px 14px;margin:10px 0}.warning strong{color:var(--warn)}.note{border-left:4px solid var(--teal);background:#f3f8f8;padding:12px 14px;margin:10px 0}table{width:100%;border-collapse:collapse;table-layout:fixed}th,td{text-align:left;padding:9px 10px;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}th{background:#edf6f5;color:var(--ink);font-size:12px}th:first-child{width:7%}th:nth-child(2){width:34%}th:last-child{width:23%}.ok{font-weight:700;color:var(--teal)}.pending{font-weight:700;color:var(--warn)}article.evidence{border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin:12px 0;overflow-wrap:anywhere}pre{white-space:pre-wrap;overflow-wrap:anywhere;line-height:1.45;font:12px/1.45 ui-monospace,SFMono-Regular,Consolas,monospace;margin:8px 0;color:var(--ink)}.digest{font:10px/1.4 ui-monospace,Consolas,monospace;color:var(--muted);overflow-wrap:anywhere}footer{margin-top:24px;padding-top:16px;border-top:1px solid var(--line);font-size:12px;color:var(--muted)}@media(max-width:600px){main{margin:0;padding:20px 16px;border:0;border-radius:0}.numbers{gap:5px}.number{padding:10px 8px}.number strong{font-size:22px}th,td{font-size:12px;padding:6px 5px}h1{font-size:25px}}@media print{body{background:#fff;font-size:12px}main{border:0;border-radius:0;margin:0;padding:0;max-width:none}h1{font-size:24px}h2{break-after:avoid}article,.number,.warning,.note,tr{break-inside:avoid}thead{display:table-header-group}.numbers{margin:10px 0}pre{font-size:10px}footer{break-inside:avoid}@page{margin:16mm}}
</style></head><body><main>'''
def request(text):
    if not isinstance(text,str) or not text.strip() or len(text)>240:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if sensitive(text) or scrub(text)!=text:return "hold" if LEAD.match(t) else None
    if REQUEST.fullmatch(t):return "report"
    if LEAD.match(t) and EXTRA.search(t):return "hold"
    return None
def sha(text):return hashlib.sha256(text.encode("utf-8")).hexdigest()
def _hex(s):return isinstance(s,str) and re.fullmatch(r"[a-f0-9]{64}",s) is not None
def _escape(s):return html.escape(s,quote=True)
def rows_from(steps,reports):
    if not 1<=len(reports)<=len(steps)<=6:raise ValueError("no verified reads")
    return [{"path":step.path,"tool":step.kind,"status":"verified" if i<len(reports) else "unconfirmed","report":reports[i] if i<len(reports) else "","report_sha":sha(reports[i]) if i<len(reports) else ""}for i,step in enumerate(steps)]
def render(doc):
    rows=doc["rows"];good=doc["verified"];total=len(rows)
    facts=[interpret(r["tool"],r["path"],r["report"]) for r in rows if r["status"]=="verified"]
    warnings=sorted((f for f in facts if f[0]>0),key=lambda f:-f[0]);other=[f for f in facts if f[0]==0]
    out=[HEADER,'<header><div class="tag">Bob AI / kontrola lokalna</div><h1>Raport z kontroli plików</h1><p class="muted">Podsumowanie zapisanych wcześniejszych odczytów, nie ponowny pomiar ani pełna diagnoza.</p></header>',
         '<section class="numbers" aria-label="Stan kontroli">',f'<div class="number"><strong>{good}/{total}</strong>Potwierdzone odczyty</div><div class="number"><strong>{len(warnings)}</strong>Ustalenia do sprawdzenia</div><div class="number"><strong>{total-good}</strong>Niepotwierdzone kroki</div></section>',
         '<section><h2>Najważniejsze ustalenia</h2>']
    if warnings:
        for i,(_,fact,meaning) in enumerate(warnings,1):out.append(f'<div class="warning"><strong>{i}. {_escape(fact)}</strong><p>{_escape(meaning)}</p></div>')
    else:out.append('<div class="note">W potwierdzonych ograniczonych pomiarach nie odnotowano obsługiwanych ostrzeżeń. Nie dowodzi to braku usterek.</div>')
    if other:
        out.append('<h3>Pozostałe potwierdzone ustalenia</h3>')
        for _,fact,meaning in other:out.append(f'<div class="note"><strong>{_escape(fact)}</strong><p>{_escape(meaning)}</p></div>')
    out.append('</section><section><h2>Zakres i stan kroków</h2><table><thead><tr><th>Nr</th><th>Plik</th><th>Pomiar</th><th>Stan</th></tr></thead><tbody>')
    for i,r in enumerate(rows,1):
        label=_escape(LABELS[r["tool"]]);state='<span class="ok">Odczyt potwierdzony</span>' if r["status"]=="verified" else '<span class="pending">Niepotwierdzony</span>'
        out.append(f'<tr><td>{i}</td><td>{_escape(r["path"])}</td><td>{label}</td><td>{state}</td></tr>')
    out.append('</tbody></table></section><section><h2>Dowody z narzędzi</h2>')
    for i,r in enumerate(rows,1):
        if r["status"]!="verified":continue
        out.append(f'<article class="evidence"><h3>{i}. {_escape(r["path"])} — {_escape(LABELS[r["tool"]])}</h3><pre>{_escape(r["report"])}</pre><p class="digest">SHA-256 tekstu dowodu: {r["report_sha"]}</p></article>')
    if good<total:out.append('<div class="note"><strong>Plan niepełny.</strong> Nie ma potwierdzonych wyników dla pozostałych kroków. Wnioski ich nie obejmują; w rozmowie można wznowić plan.</div>')
    out.append('</section><footer><p>Raport dotyczy stanu z poprzednich odczytów. Nie potwierdza bieżącej zawartości ani przyczyny problemu. Nie pobierano danych z internetu, nie uruchamiano projektu, nie rozpakowywano i nie zmieniano sprawdzanych plików. Nie odczytano ich ponownie podczas przygotowania raportu.</p><p class="digest">Identyfikator zapisanego planu: '+doc["plan_sha"]+'</p></footer></main></body></html>')
    return "\n".join(out)+"\n"
def capture(a,steps,reports):
    doc={"version":VERSION,"project":a["project"],"plan_sha":a["plan_sha068"],"goal_sha":a["source068"],"verified":len(reports),"rows":rows_from(steps,reports)}
    doc["snapshot_sha"]=digest(doc);data=render(doc);doc["html_sha"]=sha(data)
    if len(data.encode("utf-8"))>LIMIT:raise ValueError("report bound")
    return doc
def valid(a,project):
    """Render inert bytes from a bounded copied snapshot; no project I/O."""
    try:
        if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("goal_flow068") is not True or a.get("project")!=project or not _hex(project):return None
        doc=a.get(KEY)
        if not isinstance(doc,dict) or set(doc)!={"version","project","plan_sha","goal_sha","verified","rows","snapshot_sha","html_sha"} or type(doc["version"]) is not int or doc["version"]!=VERSION or doc["project"]!=project or doc["plan_sha"]!=a.get("plan_sha068") or doc["goal_sha"]!=a.get("source068") or not all(_hex(doc[k]) for k in ("project","plan_sha","goal_sha","snapshot_sha","html_sha")):return None
        rows=doc["rows"];good=doc["verified"]
        if not isinstance(rows,list) or type(good) is not int or not 1<=good<=len(rows)<=6 or good!=a.get("verified_count068") or len(rows)!=a.get("step_count068"):return None
        import goal_flow068 as flow
        for i,r in enumerate(rows):
            if not isinstance(r,dict) or set(r)!={"path","tool","status","report","report_sha"} or r["tool"] not in LABELS or not flow.lexical_path(r["path"]):return None
            if i>=good:
                if r["status"]!="unconfirmed" or r["report"]!="" or r["report_sha"]!="":return None
            elif r["status"]!="verified" or not isinstance(r["report"],str) or not 1<=len(r["report"])<=1000 or sensitive(r["report"]) or scrub(r["report"])!=r["report"] or r["report_sha"]!=sha(r["report"]) or flow.verified_report(r["report"],r["tool"],r["path"])[0]!="returned":return None
        if digest({k:v for k,v in doc.items() if k not in ("snapshot_sha","html_sha")})!=doc["snapshot_sha"]:return None
        data=render(doc)
        return data if len(data.encode("utf-8"))<=LIMIT and sha(data)==doc["html_sha"] else None
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError):return None
def handle(chat,a,evidence):
    try:
        if not evidence:return chat.result(HOLD,anchor=a)
        steps,reports=evidence;doc=capture(a,steps,reports);kept={**a,KEY:doc}
        if valid(kept,chat.project_key()) is None:return chat.result(HOLD,anchor=a)
        warnings=sum(interpret(r["tool"],r["path"],r["report"])[0]>0 for r in doc["rows"] if r["status"]=="verified")
        return chat.result(f"Gotowy raport HTML do druku: {len(reports)}/{len(steps)} odczytów potwierdzonych, {warnings} ustaleń do sprawdzenia. Zapisz plik poniżej. Nie czytałem ponownie ani nie zmieniłem plików.",anchor=kept)
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError):return chat.result(HOLD,anchor=a)
