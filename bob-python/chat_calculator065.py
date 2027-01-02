"""Small exact local chat calculator. No code execution, eval, tools or external sources."""
import re
from fractions import Fraction
from decimal import Decimal,localcontext,ROUND_HALF_UP
from natural_chat import fold
NUM=r"-?[0-9]{1,12}(?:[.,][0-9]{1,8})?"
BAD="Nie obliczyłem wyniku: nieprawidłowe działanie, dzielenie przez zero lub przekroczony bezpieczny zakres."
MISSING="Nie mam bezpośrednio poprzedniego obliczenia procentu. Podaj procent i kwotę."
CHAIN_MISSING="Nie mam bezpośrednio poprzedniego dokładnego wyniku. Najpierw wykonaj obliczenie."
CHAIN_BAD="Nie zmieniłem wyniku. Wskaż jedno działanie z liczbą, np. „Dodaj do wyniku 10”."
CLARIFY="Nie obliczyłem niepełnego działania. Podaj same liczby i działania, a jeśli potrzebujesz danych lub innej czynności, doprecyzuj ją osobno. Nie wyszukiwałem informacji ani niczego nie zapisywałem."
def arithmetic_task(text):
    # Recognize the grammatical quantity/result slot, then classify by full
    # expression token coverage, not by a set of example utterances. A numeric
    # prefix alone grants neither calculation nor external fact retrieval.
    from everyday059 import phrase
    from calculator_app064 import operators
    raw=phrase(text)
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=re.fullmatch(r"(?:ile(?: to)?(?: jest| wynosi| bedzie)?|jaki (?:jest )?wynik(?: dzialania)?) (.+)",raw)
    question=m is not None
    if m:body=m[1]
    else:
        m=re.fullmatch(r"(?:oblicz|policz) (.+)",t)
        if not m:return None
        body=m[1]
    # Unlike a source question, the operands must all be literal quantities.
    m=re.fullmatch(rf"({NUM})\s*(?:%|procent)\s+(?:z|od)\s+({NUM})(?:\s*(zl|pln))?",body)
    if m:return ("percent",m[1],m[2],m[3] or "")
    expr=" ".join(operators(body).split())
    if re.fullmatch(r"[0-9.,+*/() x×÷−-]{1,100}",expr) and re.search(r"[0-9]",expr) and re.search(r"[+*/x×÷−-]",expr):return ("expr",expr,None,"")
    # A literal leading operand + explicit operation with missing/nonliteral
    # remainder is an incomplete/mixed mathematical task, not a public topic.
    if question and re.match(r"^\(*\s*[+-]?\s*[0-9]+(?:[.,][0-9]+)?\s*(?:[+*/×÷−-]|x(?=\s|[0-9(])|%|procent\b)",expr):
        return ("expr_clarify",None,None,"")
    return None
def request(text,a):
    if not isinstance(text,str) or len(text)>160:return None
    t=" ".join(fold(text).split()).rstrip("?!")
    m=re.fullmatch(rf"(?:ile (?:to |wynosi )?|oblicz |policz )({NUM})\s*(?:%|procent)\s+(?:z|od)\s+({NUM})(?:\s*(zl|pln))?\.?",t)
    if m:return ("percent",m[1],m[2],m[3] or "")
    m=re.fullmatch(rf"(?:a )?(?:przy|dla)\s+({NUM})(?:\s*(zl|pln))?\.?",t)
    if m and isinstance(a,dict) and a.get("kind")=="calc065" and a.get("mode")=="percent":
        return ("base",m[1],None,m[2] or "")
    m=re.fullmatch(rf"(?:a )?(?:gdy|jesli|dla)\s+({NUM})\s*(?:%|procent)\.?",t)
    if m and isinstance(a,dict) and a.get("kind")=="calc065" and a.get("mode")=="percent":return ("rate",m[1],None,"")
    m=re.fullmatch(r"(?:ile (?:to|wynosi)|oblicz|policz)\s+([0-9.,+*/() x×÷−-]{1,100})",t)
    if m and re.search(r"[+*/x×÷−-]",m[1]):return ("expr",m[1],None,"")
    task=arithmetic_task(text)
    if task is not None:return task
    body=re.sub(r"^(?:(?:a teraz|a|teraz|i teraz|prosze) )", "", t).rstrip(" .")
    specs=[
        ("add",r"dodaj (?:do (?:wyniku|tego|niego) )?"),
        ("sub",r"odejmij (?:od (?:wyniku|tego|niego) )?"),
        ("add",r"zwieksz (?:wynik|go|to) o "),
        ("sub",r"zmniejsz (?:wynik|go|to) o "),
        ("mul",r"pomnoz (?:wynik|go|to) (?:przez|razy) "),
        ("div",r"podziel (?:wynik|go|to) przez ")]
    active=isinstance(a,dict) and a.get("kind")=="calc065"
    for op,head in specs:
        m=re.fullmatch(head+rf"({NUM})(?:\s*(%|procent|zl|pln))?",body)
        if m and (active or re.search(r"\bwynik(?:u)?\b",body)):
            return ("chain_"+op,m[1],None,m[2] or "")
    if re.match(r"^(?:dodaj do wyniku|odejmij od wyniku|zwieksz wynik|zmniejsz wynik|pomnoz wynik|podziel wynik)\b",body):
        return ("chain_bad",None,None,"")
    return None
def number(x):
    if not isinstance(x,str) or not re.fullmatch(NUM,x):raise ValueError
    return Fraction(x.replace(",","."))
def check(v):
    if max(v.numerator.bit_length(),v.denominator.bit_length())>256 or abs(v)>10**18:raise ValueError
    return v
def expression(s):
    s=s.replace("×","*").replace("x","*").replace("÷","/").replace("−","-").replace(",",".")
    tokens=re.findall(r"[0-9]+(?:\.[0-9]+)?|[-+*/()]",s)
    if len(tokens)>40 or "".join(tokens)!=re.sub(r"\s","",s):raise ValueError
    i=0
    def parse(level,depth):
        nonlocal i
        if depth>10:raise ValueError
        if level==2:
            if i>=len(tokens):raise ValueError
            t=tokens[i];i+=1
            if t=="(":
                v=parse(0,depth+1)
                if i>=len(tokens) or tokens[i]!=")":raise ValueError
                i+=1;return v
            if t in ("+","-"):
                v=parse(2,depth+1);return check(v if t=="+" else -v)
            return check(number(t))
        v=parse(level+1,depth)
        while i<len(tokens) and tokens[i] in ("+-" if level==0 else "*/"):
            op=tokens[i];i+=1;w=parse(level+1,depth)
            v=check(v+w if op=="+" else v-w if op=="-" else v*w if op=="*" else v/w)
        return v
    out=parse(0,0)
    if i!=len(tokens):raise ValueError
    return out
def fmt(v):
    with localcontext() as c:
        c.prec=400;d=Decimal(v.numerator)/Decimal(v.denominator)
        denominator=v.denominator
        for p in (2,5):
            while denominator%p==0:denominator//=p
        exact=denominator==1
        if not exact:d=d.quantize(Decimal("0.0000000001"),rounding=ROUND_HALF_UP)
        s=format(d,"f");s=s.rstrip("0").rstrip(".") if "." in s else s
        return s.replace(".",",")+("" if exact else f" (w przybliżeniu; dokładnie {v.numerator}/{v.denominator})")
def result_anchor(mode,v,unit="",**fields):
    return {"kind":"calc065","mode":mode,"exact_n067":str(v.numerator),"exact_d067":str(v.denominator),"unit":unit,**fields}
def prior_exact(a):
    if not isinstance(a,dict) or a.get("kind")!="calc065":return None
    n,d=a.get("exact_n067"),a.get("exact_d067")
    if not isinstance(n,str) or not isinstance(d,str) or not re.fullmatch(r"-?[0-9]{1,78}",n) or not re.fullmatch(r"[1-9][0-9]{0,77}",d):return None
    return check(Fraction(int(n),int(d)))
def run(cmd,a):
    mode,x,y,unit=cmd
    if mode=="expr_clarify":return CLARIFY,None
    if mode=="expr":
        v=expression(x);return "Obliczenie lokalne: "+x+" = "+fmt(v),result_anchor("expr",v)
    if mode.startswith("chain_"):
        old=prior_exact(a)
        if old is None:return CHAIN_MISSING,None
        if mode=="chain_bad":return CHAIN_BAD,a
        operand=number(x);op=mode[6:];prior_unit=a.get("unit","")
        if prior_unit not in ("","zl","pln"):raise ValueError
        if unit in ("zl","pln") and (not prior_unit or op not in ("add","sub")):return CHAIN_BAD,a
        if unit in ("%","procent"):
            if op not in ("add","sub") or operand<0:return CHAIN_BAD,a
            delta=check(old*operand/100);change=delta if op=="add" else -delta
            v=check(old+change);operation=(" + " if op=="add" else " - ")+fmt(operand)+"% wartości"
        else:
            if op=="add":v=check(old+operand);symbol="+"
            elif op=="sub":v=check(old-operand);symbol="-"
            elif op=="mul":v=check(old*operand);symbol="×"
            elif op=="div":v=check(old/operand);symbol="÷"
            else:raise ValueError
            operation=" "+symbol+" "+fmt(operand)
        label=" zł" if prior_unit else ""
        return "Poprzedni dokładny wynik: "+fmt(old)+label+operation+" = "+fmt(v)+label+". Obliczenie lokalne.",result_anchor("chain",v,prior_unit)
    if mode in ("base","rate"):
        if not isinstance(a,dict) or a.get("kind")!="calc065" or a.get("mode")!="percent":return MISSING,None
        prior_unit=a.get("unit","")
        if prior_unit not in ("","zl","pln"):raise ValueError
        if unit and prior_unit and unit!=prior_unit:raise ValueError
        unit=unit or prior_unit
        y=x if mode=="base" else a.get("base")
        x=a.get("rate") if mode=="base" else x
    rate,base=number(x),number(y)
    if rate<0 or rate>100000 or base<0:raise ValueError
    label=" zł" if unit else ""
    v=check(rate*base/100)
    return f"{fmt(rate)}% z {fmt(base)}{label} = {fmt(v)}{label}. Obliczenie matematyczne, bez innych opłat.",result_anchor("percent",v,unit,rate=x,base=y)
def handle(chat,text,cmd,a):
    if cmd[0]=="expr_clarify":
        import personal_memory,project_read
        if personal_memory.sensitive(text) or project_read.scrub(text)!=text:
            chat.add("user","[Pominięto prywatny zakres]")
        else:chat.add("user",text)
    else:chat.add("user",text)
    try:result,anchor=run(cmd,a)
    except (ValueError,TypeError,ArithmeticError):result,anchor=BAD,a if cmd[0].startswith("chain_") and isinstance(a,dict) and a.get("kind")=="calc065" else None
    return chat.result(result,anchor=anchor)
