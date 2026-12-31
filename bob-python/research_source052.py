"""Inspect a numbered source from the current research result, using only saved evidence."""
import re
import page_evidence,public_web,capture_time053,research_audit059
from natural_chat import fold

def request(text):
    t=fold(text.strip()).rstrip(" .!?")
    m=re.fullmatch(r"pokaz (?:odczyt|fragmenty) zrodla\s+s?(\d{1,2})",t)
    if m:return int(m[1]),""
    m=re.fullmatch(r"(?:znajdz|wyszukaj|sprawdz) w zrodle\s+s?(\d{1,2})[: ]+(.{1,120})",t)
    return (int(m[1]),m[2].strip()) if m else None

def result(anchor,index,query):
    if not isinstance(anchor,dict) or anchor.get("kind")!="research":
        return "Najpierw zadaj pytanie wymagające wyszukiwania. Potem wybierz np. „Pokaż odczyt źródła S2”."
    links=anchor.get("sources");sources=anchor.get("read_sources")
    if not isinstance(links,list) or not isinstance(sources,list) or not 1<=index<=min(9 if anchor.get("research_bundle") is True else 3,len(links),len(sources)):
        return "Nie ma takiego odczytanego źródła w ostatniej odpowiedzi."
    source=sources[index-1]
    if not isinstance(source,dict) or source.get("kind")!="web" or source.get("url")!=links[index-1] or not isinstance(source.get("excerpts"),list):
        return "Nie potwierdzono zapisanego odczytu tego źródła."
    try:
        public_web.validate(source["url"])
        if query and ("citation_indexes" in source or "body_indexes" in source):
            source = {**source, "excerpts": research_audit059.passages(source)}
        answer = page_evidence.result(source, query)
        if not query:
            import section_evidence066
            context=section_evidence066.saved_label(source)
            if context:answer=context+"\n"+answer
    except (ValueError,TypeError,KeyError):return "Nie potwierdzono zapisanego odczytu tego źródła."
    return f"Źródło S{index} z ostatniego wyszukiwania.\n"+capture_time053.label(source)+"\n"+answer+"\nNie pobierałem strony ponownie; to zachowany fragment."
