"""Conservative natural-language file diagnosis using a single local snapshot.
No model, networking, program execution, proposals, or source-value output.
"""
import ast, json, re
from project_audit052 import read_bytes
from program_adapters import safe_path
from gdscript_guard049 import issue
from duplicate_func055 import report as duplicates
from credential_check055 import report as credentials

PATH=r"([A-Za-z0-9_/-][A-Za-z0-9_./-]{0,155}\.(?:json|gd|py))"
LEADS=(r"co jest nie tak (?:w|z) (?:pliku |plikiem )?",
       r"dlaczego (?:plik )?",
       r"czemu (?:plik )?",
       r"(?:możesz|mozesz) (?:mi )?(?:sprawdzić|sprawdzic) co jest nie tak (?:w|z) (?:pliku |plikiem )?",
       r"(?:sprawdź|sprawdz|zdiagnozuj) (?:co jest nie tak (?:w|z) (?:pliku |plikiem )?|problemy w (?:pliku )?|plik )?")
def request(text):
    if not isinstance(text,str) or len(text)>240:return None
    t=re.sub(r"[ \t]+"," ",text.strip())
    for i,lead in enumerate(LEADS):
        tail=r" (?:nie działa|nie dziala|się nie wczytuje|sie nie wczytuje|nie chce się wczytać|nie chce sie wczytac)" if i in (1,2) else ""
        m=re.fullmatch(lead+PATH+tail+r"[?!]?",t,re.I)
        if m:
            p=m[1]
            if any(not x or x.startswith(".") or re.search(r"(?i)secret|credential|password|token|private_key",x) for x in p.split("/")):return None
            return p
    return None

def report(path,source):
    if len(source)>80000:raise ValueError("limit")
    rows=["Diagnoza lokalna jednego pliku (bez uruchamiania)."]
    ext=path.rsplit(".",1)[-1].lower()
    if ext=="json":
        count=0
        def pairs(items):
            nonlocal count
            seen=set()
            for k,v in items:
                if k in seen:count+=1
                seen.add(k)
            return None
        def invalid(_):raise ValueError("constant")
        try:
            depth=0;inside=False;escape=False
            for char in source:
                if inside:
                    if escape:escape=False
                    elif char=="\\":escape=True
                    elif char=='"':inside=False
                elif char=='"':inside=True
                elif char in "[{":
                    depth+=1
                    if depth>64:raise ValueError("depth")
                elif char in "]}":depth-=1
            json.loads(source,object_pairs_hook=pairs,parse_constant=invalid,parse_int=str,parse_float=str)
            rows.append("Składnia JSON: poprawna. Powtórzone klucze: "+str(count)+".")
            if count:rows.append("Problem: powtórzony klucz może nadpisać wcześniejsze ustawienie. Sprawdź wartości ręcznie przed poprawką.")
            else:rows.append("Nie wykryłem problemu ze składnią ani powtórzonymi kluczami; przyczyna może być w ustawieniach lub kodzie odczytującym.")
        except json.JSONDecodeError as e:
            rows.append(f"Błąd składni JSON: wiersz {e.lineno}, kolumna {e.colno}. Zacznij od poprawienia składni; powtórzeń nie potwierdziłem.")
        except (ValueError,RecursionError):
            rows.append("Nieprawidłowa lub zbyt złożona składnia JSON; powtórzeń nie potwierdziłem.")
    elif ext=="gd":
        prob=issue(source)
        rows.append("Ograniczona kontrola GDScript: "+("rozpoznano typowy błąd." if prob else "nie wykryto obsługiwanych typowych błędów."))
        if prob:rows.append("Następny krok: sprawdź deklaracje zmiennych i typy operandów.")
        try:
            line=duplicates(source).splitlines()[0]
            rows.append(line)
            if not line.startswith("Powtórzone nazwy funkcji najwyższego poziomu: 0."):rows.append("Sprawdź powtórzone deklaracje przed uruchomieniem Godot.")
        except ValueError:rows.append("Nie potwierdziłem powtórzonych deklaracji.")
        rows.append("To nie jest pełny parser Godot; uruchomienie może ujawnić dalsze błędy.")
    elif ext=="py":
        try:ast.parse(source);rows.append("Składnia Python: poprawna. Błędy działania wymagają dalszych testów.")
        except SyntaxError as e:rows.append(f"Błąd składni Python: wiersz {e.lineno or '?'}. Sprawdź wskazany wiersz.")
        except (ValueError,RecursionError):rows.append("Nie potwierdziłem składni Python.")
    else:raise ValueError("format")
    try:rows.append(credentials(source).splitlines()[0])
    except ValueError:rows.append("Kontrola danych dostępowych: niepotwierdzona.")
    rows.append("Tylko rozpoznane kontrole, nie diagnoza działania całej aplikacji. Nie wyświetlam wartości, nie wysyłam ani nie zmieniam pliku.")
    return "\n".join(rows)

def run(w,path):
    safe_path(w.root,path,{".json",".gd",".py"})
    return report(path,read_bytes(w,path).decode("utf-8-sig"))
