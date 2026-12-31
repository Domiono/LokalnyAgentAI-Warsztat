"""Conservative tool intent evidence from already-installed, pure request parsers.
Not a dispatcher: no project reads, model invocation, web or creative task.
"""
import re
from program_adapters import clean_part
from natural_chat import fold,identity_question,writing
from personal_memory import sensitive
from project_read import scrub
import project_context059,static_check051,artifact_intent065
import research_claim065,research_investigation065,research_multifacet063
import example_repair059,project_example_repair065,asset_repair061
import creative_intent

LABELS={"A":"rozmowa lub tekst","B":"publiczny research","C":"lokalny odczyt projektu",
        "D":"propozycja zmiany kodu do zatwierdzenia","E":"tworzenie zasobu","F":"wstrzymanie / doprecyzowanie"}
def path_ok(path):
    if not isinstance(path,str) or not path or len(path)>400 or ":" in path or "\\" in path:return False
    return (len(path.split("/"))<=8 and all(clean_part(p) for p in path.split("/")) and
            bool(re.fullmatch(r"[^\r\n]+\.[A-Za-z0-9]{1,8}",path)) and
            not sensitive(path) and scrub(path)==path)
def route(text):
    if (type(text) is not str or not 1<=len(text)<=400 or sensitive(text) or scrub(text)!=text
            or any(ord(c)<32 or ord(c)==127 for c in text)):return "F",()
    found={}
    def add(kind,parser,condition):
        if condition:found.setdefault(kind,[]).append(parser)
    if identity_question(text) or writing(text):add("A","rozmowa/tekst",True)
    a=research_claim065.request(text);b=research_investigation065.request(text);c=research_multifacet063.request(text)
    # A parser explicitly recognizing but rejecting an invalid request is not evidence.
    if any(v is not None and not v for v in (a,b,c)):return "F",()
    add("B","sprawdzanie tezy publicznej",bool(a));add("B","badanie aspektów publicznych",bool(b or c))
    p=project_context059.request(text,None)
    add("C","lokalny podgląd",bool(p and p[0] in ("read","range") and p[1] and project_context059._path_ok(p[1]) and path_ok(p[1])))
    add("C","kontrola składni",path_ok(static_check051.requested(text)))
    art=artifact_intent065.request(text)
    if art and art[2]:return "F",()
    add("C","pomiar artefaktu",bool(art and len(art[1])==1 and path_ok(art[0])))
    add("D","dopasowanie wzoru",path_ok(example_repair059.request(text)))
    add("D","naprawa wg testów projektu",project_example_repair065.request(text))
    add("D","naprawa odwołania",path_ok(asset_repair061.request(text)))
    add("E","zadanie twórcze",creative_intent.explicit_creative(text) in ("material","model3d","image","image_real"))
    if len(found)!=1:return "F",()
    kind,names=next(iter(found.items()))
    return kind,tuple(names)
def request(text):
    if not isinstance(text,str) or len(text)>650:return None
    m=re.fullmatch(r"(?isu)(?:oceń|ocen|sprawdź|sprawdz) typ zadania\s*:\s*(.*)",text.strip())
    if not m:return None
    return m[1].strip()
def report(text):
    kind,evidence=route(text)
    if kind=="F":return "Nie potwierdziłem jednego typu zadania. Doprecyzuj oczekiwany wynik; nie uruchamiam narzędzi ani nie zgaduję."
    return ("Rozpoznany typ zadania: "+LABELS[kind]+". Dowód rozpoznania: "+", ".join(evidence)+
            ". To wyłącznie rozpoznanie istniejącą regułą, nie potwierdzenie możliwości wykonania. Nie uruchamiam narzędzi, modelu ani nie zmieniam danych.")
