"""Side-by-side literal evidence from the current verified research, not a new search."""
import re
from capture_time053 import label
from natural_chat import fold
from public_web import validate,clean
import page_evidence
import research_audit059
def request(text):
    t=fold(text.strip()).rstrip(" .!?")
    m=re.fullmatch(r"(?:porownaj|zestaw) (?:odczytane |zapisane )?zrodla(?: pod katem| w sprawie| na temat)?[: ]+(.{1,120})",t)
    return m.group(1).strip() if m else None
def result(anchor,query):
    header="Porównanie zachowanych źródeł (bez nowego wyszukiwania):"
    if not isinstance(anchor,dict) or anchor.get("kind")!="research":return header+" Najpierw zadaj pytanie wymagające researchu."
    keys = page_evidence.local_keys(query)
    if len(keys) > page_evidence.MAX_QUERY_TERMS:
        return header + " " + page_evidence.SHORTEN
    if not keys:return header+" Podaj konkretne hasło do porównania."
    links,rows=anchor.get("sources"),anchor.get("read_sources")
    if not isinstance(links,list) or not isinstance(rows,list):return header+" Nie ma potwierdzonych odczytów."
    valid=0;out=[header];legacy=False
    for i in range(min(9 if anchor.get("research_bundle") is True else 3,len(links),len(rows))):
        row,url=rows[i],links[i]
        if not isinstance(row,dict) or row.get("kind")!="web" or not isinstance(url,str) or row.get("url")!=url or not isinstance(row.get("excerpts"),list):continue
        try:validate(url)
        except (ValueError,TypeError):continue
        if "citation_indexes" in row or "body_indexes" in row:
            excerpts = research_audit059.passages(row)
        else:
            excerpts = list(dict.fromkeys(clean(x,350) for x in row["excerpts"][:128]
                                          if isinstance(x,str) and clean(x,350)))
            legacy |= bool(excerpts)
        if not excerpts:continue
        valid+=1;out.append(f"[S{i+1}] {url}");out.append(label(row))
        matches = [text for found, _, text in page_evidence.matches(excerpts, keys) if found == keys]
        out.extend("• „"+v+"”" for v in matches[:2])
        if not matches:out.append("• Brak fragmentu zawierającego wszystkie hasła w zachowanym odczycie.")
    if not valid:return header+" Nie ma potwierdzonych odczytów."
    if legacy:
        out.append("Starsze odczyty bez oznaczeń mogą zawierać także tytuły i opisy stron.")
    out.append("To zestawienie zapisanych cytatów, nie ocena prawdziwości ani dowód niezależności źródeł. Brak cytatu nie oznacza braku informacji na stronie.")
    return "\n".join(out)
