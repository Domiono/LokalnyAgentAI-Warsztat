"""Read-only, bounded diagnosis when the coding model cannot be started."""
import ast,hashlib
import diagnosis,python_lexical063,diagnosis_evidence065
from project_audit052 import safe_label

PREFIX="Model programistyczny niedostępny. Zrobiłem ograniczoną diagnozę lokalną bez modelu. "
def eligible(tool,text):
    return tool=="diagnosis" or (tool=="programming" and diagnosis.symptom(text))

def run(chat,text):
    try:
        w=chat.s.w;project=chat.project_key();listing=w.list_inventory()
        facts=diagnosis.rank_sources(listing["files"],w.read,text)
        chosen=[r for r in facts["candidates"] if r["score"]>0][:3]
        used=set();out=[PREFIX+"Nie uruchomiłem ani nie zmieniłem kodu."]
        if not chosen:out.append("Nie znalazłem pliku powiązanego z objawem; podaj dodatkowy szczegół.")
        for row in chosen:
            p=row["path"];used.add(p);source=w.read(p)
            out.append("Podejrzany plik: "+safe_label(p))
            for e in row.get("dependencies",[])[:2]:
                used.add(e["caller"]);out.append(f"Jawne wywołanie z {safe_label(e['caller'])}:{e['line']}.")
            if p.lower().endswith(".py"):
                state,line,detail=python_lexical063.scan(source)
                if state=="error":out.append(f"Rozpoznany błąd leksykalny Python: wiersz {line}, {detail}.")
                elif state=="held":out.append("Kontrola leksykalna niepełna.")
                else:out.append("Nie wykryłem niedomkniętych nawiasów ani napisów.")
                if state!="error":
                    try:ast.parse(source)
                    except SyntaxError as e:out.append(f"Parser Python zgłosił błąd składni w wierszu {e.lineno or 0}.")
                    except (ValueError,RecursionError):out.append("Parser nie ukończył sprawdzania.")
                    else:out.append("Parser Python przyjął składnię; nie sprawdzałem działania.")
            else:out.append("Tylko powiązanie nazwy lub zależności; brak parsera w tej kontroli.")
        if chat.project_key()!=project or listing!=w.list_inventory() or any(hashlib.sha256(w.read(p).encode()).hexdigest()!=facts["fingerprints"].get(p) for p in used):return PREFIX+diagnosis_evidence065.STALE
        if listing["truncated"] or facts["limited"]:out.append("Zakres odczytu ograniczony.")
        out.append("To wskazówki do dalszej diagnozy, nie potwierdzenie przyczyny objawu ani naprawa.")
        return "\n".join(out)
    except (OSError,ValueError,TypeError,KeyError,UnicodeError):return PREFIX+diagnosis_evidence065.BAD
