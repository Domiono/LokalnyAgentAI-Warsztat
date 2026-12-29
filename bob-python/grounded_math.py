"""Conservative source computations: only recognized facts with unambiguous amounts.
Not a general reasoning engine. Unknown/ambiguous inputs return None."""
import re
from decimal import Decimal
from public_web import fold
MONEY=re.compile(r"(?<![\d.,])(\d{1,7}(?:[.,]\d{1,2})?)\s*(?:zł|pln)(?![\w])",re.I)
def _values(text):return [Decimal(m.group(1).replace(",",".")) for m in MONEY.finditer(text)]
def _label(s):return re.sub(r"\s+"," ",fold(s)).strip()
def _unique(values):
    nums={v for v,_ in values}
    if len(nums)!=1:return None
    n=next(iter(nums));return n,next(i for v,i in values if v==n)
def _fmt(v):return (format(v,'f').rstrip('0').rstrip('.') if v!=v.to_integral() else str(v.quantize(Decimal(1)))).replace('.',',')
# Quantities are explicit and bounded; reject plural quantities without a clear count.
NUMBERS = {"jeden":1,"jedna":1,"jedno":1,"jednej":1,"jednym":1,"dwa":2,"dwie":2,"dwiema":2,"dwoma":2,"trzy":3,"trzema":3,"cztery":4,"czterema":4,"piec":5,"piecioma":5,"szesc":6,"szescioma":6,"siedem":7,"osiem":8,"dziewiec":9,"dziesiec":10}
NUMBER = r"\d{1,3}|" + "|".join(sorted(NUMBERS,key=len,reverse=True))
DAYS = r"dob[aeay]|dob|dzien|dni"
PORTIONS = r"porcj\w*"
def _quantity(q,nouns,singular):
    if re.search(r"(?<!\w)(?:[+-]\d+|\d+[.,]\d+)\s+(?:"+nouns+r")\b",q):return None
    if re.search(r"\b(?:"+NUMBER+r")\s+(?:lub|albo|czy|do|-)\s+(?:"+NUMBER+r")\s+(?:"+nouns+r")\b",q):return None
    matches=list(re.finditer(r"(?<![\w.,])(?P<n>"+NUMBER+r")\s+(?:"+nouns+r")\b",q))
    if matches:
        counts=[int(m["n"]) if m["n"].isdigit() else NUMBERS[m["n"]] for m in matches]
        return counts[0] if len(counts)==1 and 1<=counts[0]<=30 else None
    if re.search(r"\b(?:"+singular+r")\b",q) and not re.search(r"\b(?:doby|dob|dni)\b",q):return 1
    return None

def no_add_followup(question):
    return bool(re.fullmatch(r"(?:a\s+)?bez\s+(?:prosz\w*|dodatk\w*|srodk\w*|porcj\w*)[ .!?]*",_label(question)))
def rental(sources,question,prior=""):
    """Read explicit day/portion counts, never infer an ambiguous plural."""
    q=_label(question);context=_label(prior+" "+question)
    if not (re.search(r"\b(?:"+DAYS+r")\b",context) and "kaucj" in context and any(v in context for v in ("prosz","srodk","porcj"))):return None
    no_add=bool(re.search(r"\bbez\s+(?:prosz\w*|dodatk\w*|srodk\w*|porcj\w*)",q))
    if no_add and prior:
        if not re.fullmatch(r"(?:a\s+)?bez\s+(?:prosz\w*|dodatk\w*|srodk\w*|porcj\w*)[ .!?]*",q):return None
        days=_quantity(_label(prior),DAYS,"dobe|doba|dzien")
    else:
        if "kaucj" not in q:return None
        days=_quantity(q,DAYS,"dobe|doba|dzien")
    portions=0 if no_add else _quantity(q,PORTIONS,"porcja|porcje")
    if days is None or portions is None or (not no_add and not re.search(r"\b(?:"+NUMBER+r")\s+porcj",q)):return None
    if days>1 and portions>0 and re.search(r"\b(?:dziennie|kazdego dnia|na dobe|na dzien|codziennie|za kazd[aą] dobe)\b",q):return None
    include=portions>0
    daily=[];deposit=[];addon=[];no_delivery=None;availability=None
    for s in sources:
        sid=s["id"];rows=s["excerpts"]
        for i,row in enumerate(rows):
            plain=_label(row);money=_values(row)
            adjacent=" ".join(_label(x) for x in rows[max(0,i-1):i+2])
            if len(money)==1:
                if ("kaucj" in plain or (i>0 and re.fullmatch(r"kaucj[aei]?\s*[:.]?",_label(rows[i-1])))) and "prosz" not in plain:
                    deposit.append((money[0],sid))
                if re.search(r"\b(?:prosz\w*|srodk\w*)\b",plain) and ("porcj" in plain or "gram" in plain or "100 g" in plain) and "kaucj" not in plain:
                    addon.append((money[0],sid))
                if ("doba" in plain or "/ dobe" in plain or "za dobe" in plain or (i+1<len(rows) and re.fullmatch(r"/\s*dob[ae]",_label(rows[i+1])))) and "kaucj" not in plain and "prosz" not in plain:
                    daily.append((money[0],sid))
            if any(x in plain for x in ("nie swiadczymy uslugi dowozu","nie oferujemy dowozu","transport organizuje najemca","transport zapewniasz we wlasnym zakresie")):no_delivery=sid
            if "dostepnosc" in plain and ("potwierdz" in plain or "wymaga" in plain):availability=sid
    base=_unique(daily);dep=_unique(deposit);extra=_unique(addon) if include else (Decimal(0),None)
    if not base or not dep or not extra:return None
    charge=base[0]*days+extra[0]*portions;total=charge+dep[0]
    detail=f"Doba: {_fmt(base[0])} zł [{base[1]}]" + (f" × {days}" if days!=1 else "")
    if include:detail+=f"; porcja: {_fmt(extra[0])} zł [{extra[1]}]" + (f" × {portions}" if portions!=1 else "")
    result=[detail+".",f"Opłaty: {_fmt(charge)} zł. Kaucja zwrotna: {_fmt(dep[0])} zł [{dep[1]}]. Łącznie przy odbiorze: {_fmt(total)} zł."]
    if no_delivery:result.append(f"Brak dowozu [{no_delivery}].")
    if availability:result.append(f"Dostępność wymaga potwierdzenia [{availability}].")
    return "\n".join(result)
def resolution(sources,question):
    q=_label(question)
    scales=re.findall(r"(?<![\d.,])(\d{1,3}(?:[.,]\d+)?)\s*%",q)
    if not scales or len(scales)>4 or not any(k in q for k in ("fps","rozdzielcz","skalow")):return None
    percents=list(dict.fromkeys(Decimal(x.replace(',','.')) for x in scales))
    if any(not 10<=p<=200 for p in percents):return None
    support=None
    for s in sources:
        for row in s["excerpts"]:
            p=_label(row)
            if (("bottlenecked by the gpu (rather than by the cpu)" in p and "decreasing the resolution scale can improve performance" in p) or ("ograniczeniem jest gpu" in p and "cpu" in p and ("nie gwarantuje" in p or "nie musi" in p))):
                support=s["id"];break
        if support:break
    if not support:return None
    result=[f"Nie ma gwarancji usunięcia spadków FPS. Zmniejszenie rozdzielczości może pomóc, gdy ograniczeniem jest GPU; jeśli to CPU, poprawa nie jest gwarantowana [{support}]."]
    sizes=re.findall(r"(\d{3,5})\s*[x×]\s*(\d{3,5})",question)
    if len(set(sizes))>1:return None
    if sizes:
        w,h=map(Decimal,sizes[0])
        for percent in percents:
            neww=w*percent/Decimal(100);newh=h*percent/Decimal(100)
            pixels=(Decimal(1)-(percent/Decimal(100))**2)*100
            if neww==neww.to_integral() and newh==newh.to_integral():
                result.append(f"Przy {_fmt(percent)}% obraz 3D ma {_fmt(neww)}×{_fmt(newh)} px, czyli {_fmt(abs(pixels))}% {'mniej' if pixels>=0 else 'więcej'} pikseli; to nie jest procent zmiany FPS.")
    return " ".join(result)
def answer(sources,question,prior=""):
    return rental(sources,question,prior) or resolution(sources,question)
