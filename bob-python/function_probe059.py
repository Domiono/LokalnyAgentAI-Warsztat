"""Run numeric examples against the actual return expression. Never import project code."""
import math
import re
from decimal import Decimal, ROUND_HALF_UP

from agent import digest
from project_audit052 import read_bytes
from natural_chat import fold
import branch_guard066,local_chain066

LIMIT=1_000_000_000_000
UNSUPPORTED=("Nie mogę sprawdzić tego przykładu. Obsługuję proste obliczenia: do trzech zmiennych lub jedno porównanie z gałęziami return "
             "w pliku .py lub .gd. Nie uruchomiłem projektu.")
HELP=("Podaj od 1 do 12 prób. Przykład „Przetestuj funkcję w pliku cena.py dla 100 i 20 "
      "wynik 80 oraz 50 i 10 wynik 45”.")
STALE="Plik zmienił się od przygotowania poprawki. Pomiń ją i przygotuj nową."
NO_PATCH="Wybierz jedną aktualną poprawkę w pliku .py lub .gd."
AUTO={
    "alpha":[((-2,),0),((0.25,),0.25),((1,),1),((3,),1)],
    "stock":[((8,2),6),((2,8),0),((0,1),0),((8,0),8)],
    "percent":[((100,20),80),((200,10),180),((10,0),10),((10,100),0),((50,12.5),43.75)],
    "mean":[((8,2),5),((10,0),5),((-8,2),-3),((1.5,2.5),2),((0,0),0)]
}
NUMBER=r"(-?[0-9]{1,8}(?:[.,][0-9]{1,6})?)"
EXAMPLE=re.compile(NUMBER+r"(?:\s+i\s+"+NUMBER+r")?\s*(?:->|=>|→|wynik|oczekuje|ma dac|powinno byc)\s*"+NUMBER)
PATH=r"[A-Za-z0-9_-][A-Za-z0-9_./-]{0,155}\.(?:py|gd)"
NAME=r"[A-Za-z_][A-Za-z_0-9]{0,47}"
TOK=re.compile(r"[0-9]{1,12}(?:\.[0-9]{1,9})?|"+NAME+r"|[-+*/(),]")
RESERVED=set(("int float self super pass var const return func extends def import if else elif for in as "
              "or and not while match setget break continue await async lambda class yield from is global "
              "True False None true false null assert raise try except finally del with nonlocal "
              "min max clampf maxi").split())


def safe(path):
    return bool(path and re.fullmatch(PATH,path,re.I|re.ASCII)
                and all(part and not part.startswith(".") for part in path.split("/"))
                and not re.search("secret|credential|password|token|private_key",path,re.I))


def request(text):
    if not isinstance(text,str) or len(text)>1200 or "\n" in text:
        return None
    t=re.sub(r"[ \t]+"," ",text.strip()).rstrip(" .!?")
    m=re.fullmatch(r"(?:(?:bob,?|pros[zż][ęe]) )*(?:przetestuj|testuj|sprawd[zź]) "
                   r"(funkcj[ęe](?: w(?: pliku)?)?|poprawk[ęe])(?: ("+PATH+r"))? dla (.*)",t,re.I)
    if not m:
        return None
    patch=fold(m[1])=="poprawke"
    path=m[2]
    items=re.split(r"\s*(?:;|\boraz\b)\s*",fold(m[3]))
    cases=[]
    if not 1<=len(items)<=12 or (not patch or path is not None) and not safe(path):
        return "help",None,[]
    for item in items:
        match=EXAMPLE.fullmatch(item)
        if not match:
            return "help",None,[]
        nums=[float(x.replace(",",".")) for x in match.groups() if x is not None]
        cases.append((tuple(nums[:-1]),nums[-1]))
    return ("patch" if patch else "file"),path,cases


def require(condition):
    if not condition:
        raise ValueError("outside supported numeric subset")


class ZeroDivisor(ValueError):
    """Distinguish a reproduced division failure from unsupported syntax."""


class Numeric:
    """A number tracks integral operations to preserve GDScript division semantics."""
    def __init__(self,value,whole=False):
        require(math.isfinite(value) and abs(value)<=LIMIT and (not whole or int(value)==value))
        self.v=value
        self.whole=whole


class Expression:
    def __init__(self,body,gd):
        self.gd=gd
        require(0<len(body)<=512)
        tokens=[]
        at=0
        while at<len(body):
            if body[at] in " \t":
                at+=1
                continue
            m=TOK.match(body,at)
            require(m is not None and len(tokens)<100)
            tokens.append(m[0])
            at=m.end()
        require("--" not in body and "++" not in body and "//" not in body)
        self.tokens=tokens

    def take(self,token):
        if self.i<len(self.tokens) and self.tokens[self.i]==token:
            self.i+=1
            return True
        return False

    def atom(self,depth):
        require(depth<=16 and self.i<len(self.tokens))
        if self.take("-"):
            n=self.atom(depth+1)
            return Numeric(-n.v,n.whole)
        if self.take("("):
            n=self.expr(depth+1)
            require(self.take(")"))
            return n
        token=self.tokens[self.i]
        self.i+=1
        if token in self.vars:
            return self.vars[token]
        if token[0].isdigit():
            require(not (len(token)>1 and token[0]=="0" and token[1]!="."))
            return Numeric(float(token),"." not in token)
        require(token in (("maxi","clampf") if self.gd else ("min","max")) and self.take("("))
        a=self.expr(depth+1)
        require(self.take(","))
        b=self.expr(depth+1)
        if token=="clampf":
            require(self.take(","))
            c=self.expr(depth+1)
            require(b.v<=c.v)
            value=Numeric(max(b.v,min(a.v,c.v)))
        else:
            require(token!="maxi" or a.whole and b.whole)
            value=(min if token=="min" else max)(a,b,key=lambda n:n.v)
        require(self.take(")"))
        return value

    def product(self,depth):
        v=self.atom(depth)
        while True:
            if self.take("*"):
                w=self.atom(depth)
                v=Numeric(v.v*w.v,v.whole and w.whole)
            elif self.take("/"):
                w=self.atom(depth)
                if w.v==0:
                    raise ZeroDivisor("zero")
                integer=self.gd and v.whole and w.whole
                if integer:
                    q=abs(int(v.v))//abs(int(w.v))
                    v=Numeric(float(-q if (v.v<0)!=(w.v<0) else q),True)
                else:
                    v=Numeric(v.v/w.v)
            else:
                return v

    def expr(self,depth):
        v=self.product(depth)
        while True:
            if self.take("+"):
                sign=1
            elif self.take("-"):
                sign=-1
            else:
                return v
            w=self.product(depth)
            v=Numeric(v.v+sign*w.v,v.whole and w.whole)

    def evaluate(self,values):
        self.vars=values
        self.i=0
        n=self.expr(0)
        require(self.i==len(self.tokens))
        return n


class Function:
    def __init__(self,source,gd):
        require(len(source)<=12000 and not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f]|\r(?!\n)",source))
        lines=source.split("\n")
        require(len(lines)<=100)
        rows=[s.rstrip(" \t\r") for s in lines if s.strip(" \t\r") and not s.lstrip(" \t").startswith("#")]
        if gd:
            require(rows and rows.pop(0)=="extends RefCounted")
        branch=branch_guard066.parse(rows);chain=local_chain066.parse(rows,gd)
        require(len(rows)==2 or branch is not None or chain is not None)
        header=re.fullmatch(("func" if gd else "def")+r"[ \t]+("+NAME+r")\(([^()]{1,180})\)"
                            r"(?:[ \t]*->[ \t]*(int|float))?[ \t]*:",rows[0],re.ASCII)
        body=re.fullmatch(r"[ \t]+return[ \t]+(.+)",rows[1],re.ASCII)
        require(header and (body or branch is not None or chain is not None) and (not gd or header[3]))
        self.ret=header[3]
        self.gd=gd
        self.name=header[1]
        self.params=[]
        used={self.name}
        require(self.name not in RESERVED)
        for arg in header[2].split(","):
            m=re.fullmatch("("+NAME+r")(?:[ \t]*:[ \t]*(int|float))?",arg.strip(" \t"))
            require(m and m[1] not in used|RESERVED and (not gd or m[2]))
            used.add(m[1])
            self.params.append((m[1],m[2]))
        require(1<=len(self.params)<=2)
        self.branch=None;self.chain=None
        if chain is not None:
            if not gd:
                import ast
                try:ast.parse(source)
                except SyntaxError as exc:raise ValueError("outside supported numeric subset") from exc
            declarations,returned=chain;self.chain=[];allowed={key for key,_ in self.params}
            for name,kind,value in declarations:
                require(name not in used|RESERVED);expr=Expression(value,gd);require(branch_guard066.valid_tokens(expr.tokens,allowed,gd))
                self.chain.append((name,kind,expr));used.add(name);allowed.add(name)
            self.expr=Expression(returned,gd);require(branch_guard066.valid_tokens(self.expr.tokens,allowed,gd));self.fallback=None
            return
        if branch is not None:
            if not gd:
                import ast
                try:ast.parse(source)
                except SyntaxError as exc:raise ValueError("outside supported numeric subset") from exc
            left,op,right,yes,no=branch
            self.branch=(Expression(left,gd),op,Expression(right,gd),Expression(yes,gd),Expression(no,gd))
            allowed={key for key,_ in self.params}
            for expr in (self.branch[0],self.branch[2],self.branch[3],self.branch[4]):
                require(branch_guard066.valid_tokens(expr.tokens,allowed,gd))
            self.fallback=None;self.expr=self.branch[4]
            return
        # The only supported conditional is a literal fallback on a zero divisor.
        guard=re.fullmatch(r"(-?(?:0|[1-9][0-9]{0,5})) if ("+NAME+r") == 0 else ("+NAME+r") / ("+NAME+r")",body[1])
        self.fallback=None
        if guard:
            require(len(self.params)==2 and self.params[0][0]==guard[3]
                    and self.params[1][0]==guard[2]==guard[4])
            self.fallback=int(guard[1])
        self.expr=Expression(guard[3]+" / "+guard[4] if guard else body[1],gd)

    def branch_taken(self,args):
        require(self.branch is not None and len(args)==len(self.params))
        scope={key:Numeric(value,self.gd and typ=="int") for (key,typ),value in zip(self.params,args)}
        left,op,right,_,_=self.branch
        return branch_guard066.compare(left.evaluate(scope).v,op,right.evaluate(scope).v)

    def call(self,args):
        require(len(args)==len(self.params))
        scope={key:Numeric(value,self.gd and typ=="int") for (key,typ),value in zip(self.params,args)}
        if self.fallback is not None and args[1]==0:
            return self.fallback
        if self.chain is not None:
            for name,kind,expr in self.chain:
                value=expr.evaluate(scope)
                require(not self.gd or kind!="int" or value.whole)
                scope[name]=Numeric(value.v,False) if kind=="float" else value
        answer=(self.branch[3] if self.branch_taken(args) else self.branch[4]).evaluate(scope) if self.branch is not None else self.expr.evaluate(scope)
        require(not self.gd or self.ret!="int" or answer.whole)
        return answer.v


def fmt(value):
    n=Decimal(str(value)).quantize(Decimal("0.000000001"),rounding=ROUND_HALF_UP)
    return "0" if not n else format(n,"f").rstrip("0").rstrip(".").replace(".",",")


def check(path,source,cases):
    require(safe(path) and 1<=len(cases)<=12)
    f=Function(source,path.lower().endswith(".gd"))
    errors=[]
    for args,expected in cases:
        try:got=f.call(args)
        except ZeroDivisor:
            if f.branch is None and f.chain is None:raise
            errors.append("Dzielenie przez zero w obliczeniu.");continue
        if not math.isclose(got,expected,rel_tol=0,abs_tol=1e-8):
            errors.append(f"Dla {' i '.join(map(fmt,args))} wynik {fmt(got)}, oczekiwano {fmt(expected)}.")
    return len(cases)-len(errors),errors


def verify(kind,path,old,new):
    fixtures=AUTO[kind]
    score,errors=check(path,old,fixtures)
    passed,left=check(path,new,fixtures)
    require(errors and not left)
    return f" Testy wyrażenia przed zmianą {score}/{len(fixtures)}, po zmianie {passed}/{len(fixtures)}."


def fresh(work,row):
    if not row.get("old") or row.get("undo"):
        return False
    if row.get("exact_old"):
        return digest(read_bytes(work,row["path"]).decode("utf-8"))==row["exact_old"]
    return digest(work.read(row["path"]))==row["old"]


def run(work,req):
    kind,path,cases=req
    if kind=="help":
        return HELP
    try:
        if kind=="patch":
            rows=[p for p in work.pending.values() if path is None or path==p["path"]]
            if len(rows)!=1 or not safe(rows[0]["path"]) or work.groups:
                return NO_PATCH
            row=rows[0]
            path=row["path"]
            if not fresh(work,row):
                return STALE
            source=row["text"]
        else:
            source=read_bytes(work,path).decode("utf-8")
        score,errors=check(path,source,cases)
        if kind=="patch" and not fresh(work,row):
            return STALE
        label="Propozycja" if kind=="patch" else "Plik"
        return "\n".join([f"{label} {path}. Testy wyrażenia {score}/{len(cases)}.",*errors[:3],
                          "Policzyłem sam wzór z return. Nie uruchamiałem projektu."])
    except (OSError,ValueError,TypeError):
        return UNSUPPORTED
