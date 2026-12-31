"""Rebind exact displayed quotes to their actual local source ordinal.
Never infer attribution from a source list or a quote elsewhere in the answer.
"""
import re
import research_audit059 as audit
from research_report068 import safe
BASE="Podstawa poprzedniej odpowiedzi: dokładnie pokazane cytaty z rzeczywiście odczytanych źródeł."
HOLD="Nie potwierdziłem konkretnego cytatu przypisanego do źródła w tej poprzedniej odpowiedzi. Nie zgaduję podstawy ani nie pobierałem stron ponownie."
ASK={"skad to wiesz","a skad to wiesz","na czym opierasz odpowiedz","na jakiej podstawie to piszesz","na jakiej podstawie to twierdzisz","ktory fragment to potwierdza"}
HEADER=re.compile(r"^(?:Krótka definicja z odczytanej strony )?\[S([1-9])\](?:\s*:\s*|\s+|$)(.*)$")
URL=re.compile(r"https://[^\s]+")
def visible(a,previous):
    if not isinstance(previous,str) or not previous or len(previous)>20000:return []
    sources=audit._sources(a);bound=None;out=[];seen=set()
    def add(i,line):
        _,row,parts=sources[i-1]
        # Only quoted literal text, never an URL/title or a heading alone.
        ranked=[]
        for v in parts:
            if "„"+v+"”" in line and safe(v):
                ranked.append((line.index("„"+v+"”"),v))
        for _,v in sorted(ranked):
            if (i,v) not in seen:
                seen.add((i,v));out.append((i,v,row))
    for raw in previous.splitlines():
        line=raw.strip();m=HEADER.fullmatch(line)
        if m:
            i=int(m[1]);rest=m[2];bound=None
            if i>len(sources) or re.search(r"\[S[1-9]\]",re.sub(r"„[^”]*”","",rest)):continue
            _,row,_=sources[i-1]
            # A source-labelled line may carry a URL before the first quote.
            # Refuse a different URL rather than matching another source's text.
            urls=URL.findall(rest.split("„",1)[0])
            if urls and any(u!=row["url"] and u.rstrip(".,;:")!=row["url"] for u in urls):continue
            bound=i
            if not rest.startswith(("Nagłówek sekcji","Tabela ")):add(i,rest)
            continue
        if bound is None:continue
        if line.startswith(("• „","Cytat z treści: „")):add(bound,line)
        elif line.startswith(("Odczyt zapisany:","Publikacja:","Aktualizacja:","Nagłówek sekcji")):continue
        else:bound=None
    return out[:7]
def answer(a,previous,quote_line):
    items=visible(a,previous)
    if not items:return HOLD
    out=[BASE]
    out.extend(quote_line(i,v,row) for i,v,row in items[:6])
    if len(items)>6:out.append("Pokazuję pierwszych sześć dokładnie przypisanych cytatów.")
    out.append("To potwierdza, co rzeczywiście pokazano z odczytu. Nie potwierdza automatycznie prawdziwości wszystkich wniosków ani aktualności. Nie pobierałem stron ponownie.")
    return "\n".join(out)
