"""Small exact local chat calculator. No code execution, eval, tools or external sources."""
import re
from fractions import Fraction
from decimal import Decimal,localcontext,ROUND_HALF_UP
from natural_chat import fold
NUM=r"-?[0-9]{1,12}(?:[.,][0-9]{1,8})?"
BAD="Nie obliczyłem wyniku: nieprawidłowe działanie, dzielenie przez zero lub przekroczony bezpieczny zakres."
MISSING="Nie mam bezpośrednio poprzedniego obliczenia procentu. Podaj procent i kwotę."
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
def run(cmd,a):
    mode,x,y,unit=cmd
    if mode=="expr":return "Obliczenie lokalne: "+x+" = "+fmt(expression(x)),{"kind":"calc065","mode":"expr"}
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
    return f"{fmt(rate)}% z {fmt(base)}{label} = {fmt(check(rate*base/100))}{label}. Obliczenie matematyczne, bez innych opłat.",{"kind":"calc065","mode":"percent","rate":x,"base":y,"unit":unit}
def handle(chat,text,cmd,a):
    chat.add("user",text)
    try:result,anchor=run(cmd,a)
    except (ValueError,TypeError,ArithmeticError):result,anchor=BAD,None
    return chat.result(result,anchor=anchor)
