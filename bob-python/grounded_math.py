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
def rental(sources,question,prior=""):
    """One day/one named optional powder portion, or clear no-add-on follow-up."""
    q=_label(question);context=_label(prior+" "+question)
    if not (re.search(r"\b(?:dob[eay]|dobe|dzien)\b",context) and "kaucj" in context and any(v in context for v in ("prosz","srodk","porcj"))):return None
    no_add=bool(re.search(r"\bbez\s+(?:prosz\w*|dodatk\w*|srodk\w*|porcj\w*)",q))
    include=bool(re.search(r"\b(?:jedna|jedn[aą]|1)\s+porcj",q)) and not no_add
    # Follow-ups are deliberately narrow. Other changed quantities need a fresh question.
    if no_add and prior and not re.fullmatch(r"(?:a\s+)?bez\s+(?:prosz\w*|dodatk\w*|srodk\w*|porcj\w*)[ .!?]*",q):return None
    if not no_add and not (re.search(r"\b(?:dob[eay]|dobe|dzien)\b",q) and "kaucj" in q):return None
    if not (include or no_add):return None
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
    charge=base[0]+extra[0];total=charge+dep[0]
    detail=f"Doba: {_fmt(base[0])} zł [{base[1]}]"
    if include:detail+=f"; porcja: {_fmt(extra[0])} zł [{extra[1]}]"
    result=[detail+".",f"Opłaty: {_fmt(charge)} zł. Kaucja zwrotna: {_fmt(dep[0])} zł [{dep[1]}]. Łącznie przy odbiorze: {_fmt(total)} zł."]
    if no_delivery:result.append(f"Brak dowozu [{no_delivery}].")
    if availability:result.append(f"Dostępność wymaga potwierdzenia [{availability}].")
    return "\n".join(result)
def resolution(sources,question):
    q=_label(question)
    scale=re.search(r"(\d{1,3}(?:[.,]\d+)?)\s*%",q)
    if not scale or not any(k in q for k in ("fps","rozdzielcz","skalow")):return None
    percent=Decimal(scale.group(1).replace(',','.'))
    if not 10<=percent<=200:return None
    support=None
    for s in sources:
        for row in s["excerpts"]:
            p=_label(row)
            if (("bottlenecked by the gpu (rather than by the cpu)" in p and "decreasing the resolution scale can improve performance" in p) or ("ograniczeniem jest gpu" in p and "cpu" in p and ("nie gwarantuje" in p or "nie musi" in p))):
                support=s["id"];break
        if support:break
    if not support:return None
    result=[f"Nie ma gwarancji usunięcia spadków FPS. Zmniejszenie rozdzielczości może pomóc, gdy ograniczeniem jest GPU; jeśli to CPU, poprawa nie jest gwarantowana [{support}]."]
    size=re.search(r"(\d{3,5})\s*([x×])\s*(\d{3,5})",question)
    if size:
        w,h=Decimal(size.group(1)),Decimal(size.group(3))
        neww=w*percent/Decimal(100);newh=h*percent/Decimal(100)
        pixels=(Decimal(1)-(percent/Decimal(100))**2)*100
        if neww==neww.to_integral() and newh==newh.to_integral():
            result.append(f"Przy {_fmt(percent)}% obraz 3D ma {_fmt(neww)}×{_fmt(newh)} px, czyli {_fmt(abs(pixels))}% {'mniej' if pixels>=0 else 'więcej'} pikseli; to nie jest procent zmiany FPS.")
    return " ".join(result)
def answer(sources,question,prior=""):
    return rental(sources,question,prior) or resolution(sources,question)
