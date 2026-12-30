"""Explicit read-only project commands with bounded evidence; no model required."""
import re
from natural_chat import fold

MARKER="Poprzednia odpowiedź zawierała odczyt kodu projektu. Surowe dane nie są przekazywane w kontekście rozmowy. Podaj plik i konkretne zadanie, jeśli chcesz go zmienić."
def command(text):
    t=fold(text).rstrip(" ?!.")
    if t in ("pokaz pliki projektu","jakie pliki sa w projekcie","jakie sa pliki w projekcie","lista plikow projektu","wyswietl pliki projektu","pokaz liste plikow projektu"):
        return "list",""
    raw=text.strip()
    m=re.fullmatch(r"(?iu)(?:pokaż|pokaz|odczytaj)\s+(?:wiersz(?:e|y)?|lini(?:ę|e|i))\s+(\d{1,8})(?:\s*(?:–|-|do)\s*(\d{1,8}))?\s+w\s+pliku\s+([^\r\n]+?)[?!]?",raw)
    if m:
        start=int(m[1]);end=int(m[2] or m[1]);path=m[3].strip().strip('"\x27')
        return "range",(path,start,end)
    m=re.fullmatch(r"(?i)(?:znajdź|znajdz|wyszukaj|poszukaj|szukaj)\s+(?:w projekcie|w kodzie|w plikach projektu)\s+([^\r\n]+)",raw)
    if m:return "search",m.group(1).strip().rstrip("?!")
    m=re.fullmatch(r"(?i)(?:pokaż|pokaz|przeczytaj|odczytaj)\s+plik(?: projektu)?\s+([^\r\n]+)",raw)
    if m:
        path=m.group(1).strip().strip('"\x27')
        return "read",path
    return None

SECRET=re.compile(r"(?i)(?:github_pat_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]+|(?:password|haslo|hasło|token|api[_ .-]?key|secret|private[_ .-]?key)\s*[\x22\x27]?\s*[:=]\s*\S+|-----BEGIN .*PRIVATE KEY-----)")
def scrub(s):
    if SECRET.search(s):return "[ukryto wiersz mogący zawierać dane dostępowe]"
    return s

def run(work,action,arg):
    if action=="list":
        inventory=work.list_inventory()
        rows=inventory["files"][:20]
        if not rows:return "Nie znalazłem obsługiwanych plików tekstowych w wybranym folderze projektu."
        return "Pliki wybranego projektu (odczyt, bez zmian):\n"+"\n".join("• "+x for x in rows)+("\nLista skrócona; nie jest to pełny spis." if inventory["truncated"] or len(inventory["files"])>20 else "")
    if action=="search":
        if not 2<=len(arg)<=120:raise ValueError("Podaj fragment nazwy lub kodu (2–120 znaków).")
        result=work.search(arg)
        rows=result["matches"][:12]
        if not rows:
            return f"Nie znalazłem pasujących fragmentów w sprawdzonych {result['scanned']} plikach." + (" Przeszukiwanie ograniczone; nie sprawdzono całego projektu." if result["truncated"] else "")
        lines=[]
        for x in rows:
            row=scrub(x["text"])
            lines.append("• "+x["path"]+(":"+str(x["line"]) if x.get("line") else "")+" — "+row)
        return "Znalezione fragmenty (odczyt, bez zmian):\n"+"\n".join(lines)+f"\nSprawdzono {result['scanned']} plików."+(" Wyniki ograniczone." if result["truncated"] or len(result["matches"])>12 else "")
    if action in ("read", "range"):
        path, start, end = (arg, 1, 40) if action == "read" else arg
        validate_range(start, end)
        work.path(path)
        return render(path, work.read(path), start, end, preview=action == "read")[0]
    raise ValueError("Nieznany odczyt projektu.")


def validate_range(start, end):
    if start < 1 or end < start or end-start >= 40:
        raise ValueError("Podaj poprawny zakres do 40 wierszy.")


def display_units(value):
    """Use the Android UTF-16 budget without splitting supplementary characters."""
    return len(value) if value.isascii() else len(value.encode("utf-16-le", errors="surrogatepass")) // 2


def render(path, content, start, end, *, preview=False, backwards=False):
    """Return display text plus actual shown line numbers. Never parse rendered source."""
    validate_range(start, end)
    if "-----BEGIN " in content and "PRIVATE KEY-----" in content:
        return "Plik może zawierać prywatny klucz; nie pokazuję treści.", 0, 0, 0
    lines = re.split(r"\r\n|\r|\n", content)
    if not lines[-1]:
        lines.pop()
    total = len(lines)
    if start > total:
        return f"Plik {path} ma {total} wierszy; wskazany początek nie istnieje.", 0, 0, total
    final = min(end, total)
    header = f"Odczyt pliku {path} (bez zmian):" if preview else f"Odczyt wierszy {start}–{end} w pliku {path} (bez zmian):"
    used = display_units(header)
    shown = []
    limited = total > end if preview else total < end
    # Keep adjacent rows visible even when the previous page contains long lines.
    indices = range(final, start-1, -1) if backwards else range(start, final+1)
    for n in indices:
        safe = scrub(lines[n-1])
        prefix = safe[:180]
        if display_units(prefix) > 180:
            prefix = prefix.encode("utf-16-le")[:360].decode("utf-16-le", errors="ignore")
        limited |= len(safe) > len(prefix)
        line = f"{n}: {prefix}"
        cost = display_units(line) + 1
        if used + cost > 2600:
            limited = True
            break
        shown.append((n, line))
        used += cost
    if not shown:
        return "Nie mogę wyświetlić fragmentu w limicie tekstu.", 0, 0, total
    if backwards:
        shown.reverse()
    first, last = shown[0][0], shown[-1][0]
    if not preview and (first, last) != (start, end):
        header = f"Odczyt wierszy {first}–{last} w pliku {path} (bez zmian):"
    output = [header, *(line for _, line in shown)]
    if limited:
        output.append("Pokazano początek pliku." if preview else "Odczyt skrócony do istniejących wierszy i limitu tekstu.")
    return "\n".join(output), first, last, total
