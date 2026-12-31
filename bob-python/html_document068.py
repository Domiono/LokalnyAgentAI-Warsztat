"""Bounded actual HTML manual sections, using existing public body/section collector.
No new parser, attachment download, scripts or model execution.
"""
import re
from urllib.parse import urlsplit
import public_web,page_evidence,research_numbers066
KEY="html_document068"
MAX=64

def eligible(url):
    try:
        path=public_web.validate(url)[1].rstrip("/").rsplit("/",1)[-1]
        return not path or "." not in path or path.lower().endswith((".html",".htm",".xhtml"))
    except (ValueError,TypeError):return False

def capture(page):
    if not isinstance(page,dict) or not eligible(page.get("url")) or page.get("plain_document066") or page.get("public_csv065"):return None
    actual=set(x for x in page.get("evidence",[]) if isinstance(x,str))
    rows=[]
    for r in page.get("section_contexts066",[])[:MAX]:
        if not isinstance(r,dict):continue
        h,b=r.get("heading"),r.get("body")
        if isinstance(h,str) and 3<=len(h)<=120 and isinstance(b,str) and 30<=len(b)<=340 and b in actual and h==" ".join(h.split()) and b==" ".join(b.split()):
            pair=[h,b]
            if pair not in rows:rows.append(pair)
    if not rows:return None
    kept=page_evidence.anchor(page)
    kept[KEY]={"sections":rows}
    return kept

def answer(a,q=None):
    if not isinstance(a,dict) or a.get("kind")!="web" or not eligible(a.get("url")) or not isinstance(a.get(KEY),dict):return "Najpierw przeczytaj wskazany dokument HTML."
    cap=a[KEY].get("sections")
    if not isinstance(cap,list) or not 1<=len(cap)<=MAX:return "Nie potwierdziłem zachowanego tekstu dokumentu."
    keys=page_evidence.local_keys(q) if q else set()
    if q and not 1<=len(keys)<=page_evidence.MAX_QUERY_TERMS:return "Podaj do ośmiu konkretnych haseł."
    rows=[]
    for r in cap:
        if not isinstance(r,list) or len(r)!=2 or not all(isinstance(v,str) and v==" ".join(v.split()) for v in r) or not (3<=len(r[0])<=120 and 30<=len(r[1])<=340):continue
        h,b=r
        if q:
            # Heading provides context; actual body is always quoted.
            hits=page_evidence.matches([h+" "+b],keys)
            if not hits or hits[0][0]!=keys or not research_numbers066.permits(b,research_numbers066.constraints(q)):continue
        rows.append((h,b))
    if not rows:return "Nie potwierdziłem pasującego fragmentu w zachowanym dokumencie HTML. To nie oznacza braku informacji w pełnej instrukcji. Źródło: "+a["url"]
    return ("Dokument HTML — zachowane sekcje: "+a["url"]+"\n"+"\n".join(f"[sekcja: {h}] „{b}”" for h,b in rows[:4])+
        "\nOgraniczony odczyt: do 64 widocznych krótkich akapitów z nagłówkami; pokazuję najwyżej cztery, nie jest to cała instrukcja."+
        ("\nNie pobierałem dokumentu ponownie." if q else ""))
