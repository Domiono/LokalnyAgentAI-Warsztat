"""Replay a selected step from a validated, recent read-only plan."""
import hashlib,re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
KIND="plan_step067"
MISSING="Nie mam potwierdzonego planu w bieżącym kontekście i projekcie. Najpierw wykonaj plan lokalnych odczytów."
HOLD="Wskaż jeden krok planu, np. „Powtórz krok 2”. Nie wykonuję dodatkowych działań."
WORDS={"pierwszy":1,"drugi":2,"trzeci":3,"czwarty":4,"piaty":5,"szosty":6}
def digest(s):return hashlib.sha256(s.encode("utf-8")).hexdigest()
def request(text):
    if not isinstance(text,str) or len(text)>300:return None
    t=" ".join(fold(text).strip(" .!?").split())
    m=re.fullmatch(r"(?:a teraz |teraz |prosze )?(powtorz|sprawdz ponownie|przelicz ponownie|porownaj ponownie|porownaj z poprzednim wynikiem) (?:(?:krok|punkt) ([1-6]|pierwszy|drugi|trzeci|czwarty|piaty|szosty)|([1-6]|pierwszy|drugi|trzeci|czwarty|piaty|szosty) (?:krok|punkt))",t)
    if m:
        num=m[2] or m[3]
        return int(num) if num.isdigit() else WORDS[num]
    if re.match(r"^(?:(?:a teraz|teraz|prosze) )?(?:powtorz|sprawdz ponownie|przelicz ponownie|porownaj ponownie|porownaj z poprzednim wynikiem) (?:krok|punkt|pierwszy krok|drugi krok|trzeci krok|czwarty krok|piaty krok|szosty krok)\b",t):return 0
    return None

def anchor(project,text,reports):
    return {"kind":"project_read","plan_step067":True,"project":project,"source":digest(text),"reports":[digest(x) for x in reports]}
def previous(chat,a):
    import natural_read_plan066 as plan
    if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("plan_step067") is not True or a.get("project")!=chat.project_key():return None
    hashes=a.get("reports");source=a.get("source")
    if not isinstance(hashes,list) or not 2<=len(hashes)<=6 or not all(isinstance(x,str) and re.fullmatch(r"[a-f0-9]{64}",x) for x in hashes):return None
    rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 40").fetchall()
    for role,content,reset in rows:
        if reset:break
        if role=="user" and digest(content)==source:
            steps,err=plan.prepare(plan.request(content))
            return steps if not err and len(steps)==len(hashes) else None
    return None
def handle(chat,text,index,a):
    import natural_read_plan066 as plan
    steps=previous(chat,a)
    chat.add("user",text if not sensitive(text) and scrub(text)==text else "[Pominięto prywatne polecenie]")
    if not steps:return chat.result(MISSING)
    if not 1<=index<=len(steps):return chat.result(HOLD,anchor=a)
    _,ops,answer=steps[index-1]
    if not plan.safe(chat,[steps[index-1]]):return chat.result(plan.PRIVATE,anchor=a)
    report=plan.step_report(chat,steps[index-1])
    if plan.old.FAIL in report:return chat.result(f"Krok {index}: {report}",anchor=a)
    equal=digest(report)==a["reports"][index-1]
    message="Wynik jest identyczny z zapisanym wynikiem tego kroku." if equal else "Wynik różni się od zapisanego wyniku tego kroku."
    return chat.result(f"Powtarzam tylko krok {index}.\n{report}\n{message}\nNie porównywałem całej treści pliku; nie zmieniam plików.",anchor=a)
