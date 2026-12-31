"""Resolve a numbered filename-search result, with fresh metadata recheck."""
import re
from natural_chat import fold
from program_adapters import safe_path
from file_locator056 import run,request as locator_request
HOLD="Najpierw wyszukaj plik według nazwy w bieżącym projekcie. Wybierz numer z pełnej listy wyszukiwania."
STALE="Lista plików zmieniła się albo nie jest kompletna. Wyszukaj nazwę ponownie; nie wybieram starego numeru."
BAD="Wybierz dokładnie jeden numer pliku z pokazanej listy. Nie wykonuję dodatkowych działań."
WORDS={"pierwszy":1,"drugi":2,"trzeci":3,"czwarty":4,"piaty":5,"szosty":6,"siodmy":7,"osmy":8,"dziewiaty":9,"dziesiaty":10}
NUM=r"(?:[1-9]|10|"+ "|".join(WORDS)+")"
def request(text):
    if not isinstance(text,str) or len(text)>200:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=re.fullmatch(rf"(?:teraz |a teraz )?(?:wybierz|wybieram) (?:(?:plik(?: nr| numer)?) ({NUM})|({NUM}) plik)",t)
    if m:
        v=m[1] or m[2];return int(v) if v.isdigit() else WORDS[v]
    if re.match(r"^(?:(?:teraz|a teraz) )?(?:wybierz|wybieram) (?:plik (?:nr|numer)|(?:pierwszy|drugi|trzeci|czwarty|piaty|szosty|siodmy|osmy|dziewiaty|dziesiaty) plik)\b",t):return 0
    return None
def handle(chat,a,index):
    if not isinstance(a,dict) or a.get("kind")!="project_read" or a.get("project")!=chat.project_key():return chat.result(HOLD)
    name=a.get("locator_name067");items=a.get("locator_candidates067")
    if not isinstance(name,str) or locator_request("Znajdź plik "+name)!=name or not isinstance(items,list) or not 2<=len(items)<=10:return chat.result(HOLD)
    if not 1<=index<=len(items):return chat.result(BAD,anchor=a)
    actual=[]
    try:
        run(chat.s.w,name,actual)
        if actual!=items:return chat.result(STALE)
        path=items[index-1]
        safe_path(chat.s.w.root,path)
        if not chat.s.w.path(path).is_file():return chat.result(STALE)
    except (ValueError,OSError,TypeError):return chat.result(STALE)
    answer=f"Wybrano plik nr {index}: {path}. Potwierdziłem ponownie listę nazw, bez odczytu treści i zmian. Możesz napisać „Pokaż ten plik”."
    if path.lower().endswith((".json",".gd",".py")):answer+=" Możesz też napisać „Zdiagnozuj znaleziony plik”."
    import file_choice_memory069 as learned
    detail={"kind":"project_read","project":chat.project_key(),"located_path":path}
    if learned.valid(name,actual):detail.update(locator_name067=name,locator_candidates067=actual,choice_verified069=learned.finger(actual))
    return chat.result(answer,anchor=detail)
