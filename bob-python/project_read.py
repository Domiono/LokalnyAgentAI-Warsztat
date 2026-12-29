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
    if action=="range":
        path,start,end=arg
        if start<1 or end<start or end-start>=40:raise ValueError("Podaj poprawny zakres do 40 wierszy.")
        work.path(path)
        content=work.read(path)
        if "-----BEGIN " in content and "PRIVATE KEY-----" in content:raise ValueError("Plik może zawierać prywatny klucz; nie pokazuję treści.")
        lines=content.splitlines()
        if start>len(lines):return f"Plik {path} ma {len(lines)} wierszy; wskazany początek nie istnieje."
        out=[f"Odczyt wierszy {start}–{end} w pliku {path} (bez zmian):"];limited=end>len(lines)
        for i in range(start-1,min(end,len(lines))):
            row=scrub(lines[i]);limited|=len(row)>180
            shown=f"{i+1}: {row[:180]}"
            if sum(map(len,out))+len(shown)>2600:limited=True;break
            out.append(shown)
        if limited:out.append("Odczyt skrócony do istniejących wierszy i limitu tekstu.")
        return "\n".join(out)
    if action=="read":
        work.path(arg) # enforce selected project and allowed path
        text=work.read(arg)
        if "-----BEGIN " in text and "PRIVATE KEY-----" in text:raise ValueError("Plik może zawierać prywatny klucz; nie pokazuję treści.")
        lines=text.splitlines()
        result=[]
        for i,row in enumerate(lines[:40],1):
            result.append(f"{i}: {scrub(row[:180])}")
            if sum(map(len,result))>=2600:break
        return "Odczyt pliku "+arg+" (bez zmian):\n"+"\n".join(result)+("\nPokazano początek pliku." if len(result)<len(lines) or any(len(row)>180 for row in lines[:40]) else "")
    raise ValueError("Nieznany odczyt projektu.")
