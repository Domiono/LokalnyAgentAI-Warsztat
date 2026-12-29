"""Explicit low-memory syntax checks without inference or execution."""
import ast,json,re
from pathlib import Path
from gdscript_guard049 import issue

def requested(text):
    m=re.fullmatch(r"(?iu)(?:proszę\s+|prosze\s+)?(?:sprawdź|sprawdz|zweryfikuj)\s+(?:składnię|skladnie|błędy składni|bledy skladni)\s+(?:w\s+|pliku\s+)?([^\r\n]+)",text.strip())
    if not m:return None
    p=m.group(1).strip().rstrip("?!").strip('"\x27')
    return p if p.lower().endswith((".py",".json",".gd")) else None

def result(work,path):
    source=work.read(path)
    ext=Path(path).suffix.lower()
    intro=f"{path}: "
    if ext==".gd":
        prob=issue(source)
        return intro+("Rozpoznany błąd składni: "+prob if prob else "Nie znalazłem obsługiwanych typowych błędów GDScript.")+" To ograniczona kontrola, nie pełny parser Godot. Niczego nie uruchamiałem ani nie zapisałem."
    try:
        if ext==".py":ast.parse(source)
        elif ext==".json":
            def reject(c):raise ValueError(f"Niedozwolona stała JSON: {c}")
            json.loads(source,parse_constant=reject)
        else:raise ValueError("Nieobsługiwany format.")
        return intro+"Składnia poprawna. Nie uruchamiałem kodu ani nie zapisałem zmian."
    except (SyntaxError,json.JSONDecodeError) as e:
        line=getattr(e,"lineno",None)
        return intro+f"Błąd składni"+(f" w wierszu {line}" if line else "")+": "+str(e)[:160]+". Nie uruchamiałem kodu ani nie zapisałem zmian."
    except (ValueError,RecursionError) as e:
        return intro+"Nieprawidłowa lub zbyt złożona składnia: "+str(e)[:160]+". Niczego nie zapisałem."
