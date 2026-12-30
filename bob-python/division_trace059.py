"""Reproduce a narrow division failure from one local traceback. No project execution."""
import re
from agent import digest
from function_probe059 import Function, safe, require, check
from project_audit052 import read_bytes
from trace_audit052 import locations
from natural_chat import fold

REFUSE=("Nie potwierdziłem jednego błędu dzielenia przez zero w aktualnym kodzie. "
        "Potrzebuję jednego raportu i prostej funkcji zwracającej iloraz dwóch argumentów. Niczego nie zmieniłem.")
HELP=("Podaj wynik dla dzielnika zero, np. „Napraw dzielenie przez zero z logu blad.txt, zwróć 0”. "
      "Nie wybieram tej wartości za Ciebie.")
BUSY="Najpierw zatwierdź lub odrzuć oczekującą zmianę. Nie zastąpiłem jej."
LOG=r"[a-zA-Z0-9_-][a-zA-Z0-9_./-]{0,150}\.txt"
PY="Traceback (most recent call last):"
GD="SCRIPT ERROR: Division by zero error in operator '/'."
PY_ERROR={"ZeroDivisionError: division by zero","ZeroDivisionError: float division by zero"}
ZERO=r"-?(?:0|[1-9][0-9]{0,5})"


def request(text):
    if not isinstance(text,str) or len(text)>520 or "\n" in text or "\r" in text:
        return None
    t=re.sub(r"[ \t]+"," ",text.strip()).rstrip(" .!?")
    m=re.fullmatch(r"(?:(?:bob,?|pros[zż][ęe]) )?(odtw[oó]rz b[lł][aą]d|odtw[oó]rz dzielenie przez zero|"
                   r"napraw dzielenie przez zero|popraw dzielenie przez zero) "
                   r"(?:z logu|z raportu|wed[lł]ug raportu|na podstawie logu) (?:w pliku )?("+LOG+r")(.*)",t,re.I)
    if not m:
        return None
    path=m[2]
    if not safe(path[:-4]+".py") or not path.isascii():
        return ("refuse",None,None)
    if fold(m[1]).startswith("odtworz"):
        return ("read",path,None) if not m[3] else ("refuse",None,None)
    tail=fold(m[3].lstrip(" ,"))
    value=re.fullmatch(r"(?:(?:dla zera|dla dzielnika zero) )?(?:zwroc|zwracaj|wynik) ("+ZERO+r")",tail)
    return ("patch",path,int(value[1])) if value else ("help",None,None)


def location(log,paths):
    require(len(log)<=80000 and "\x00" not in log and not re.search(r"\r(?!\n)",log))
    lines=log.replace("\r\n","\n").strip("\n").split("\n")
    require(1<=len(lines)<=2000)
    py=[i for i,line in enumerate(lines) if line==PY]
    gd=[i for i,line in enumerate(lines) if line.strip().startswith("SCRIPT ERROR:")]
    require(len(py)+len(gd)==1)
    if py:
        require(lines[-1] in PY_ERROR and sum("ZeroDivisionError:" in x for x in lines)==1)
        frames=[i for i in range(py[0]+1,len(lines)) if lines[i].lstrip().startswith("File ")]
        require(frames and frames[-1]+1<len(lines)-1)
        i=frames[-1]
        m=re.fullmatch(r'  File "([^"\r\n]{1,400}\.py)", line ([1-9][0-9]{0,6}), in ([A-Za-z_][A-Za-z_0-9]{0,63})',lines[i])
        require(m)
        name=m[3]
        code=lines[i+1].strip(" \t")
    else:
        i=gd[0]+1
        require(i<len(lines) and lines[i-1].strip()==GD)
        m=re.fullmatch(r"at: ([A-Za-z_][A-Za-z_0-9]{0,63}) \(res://[A-Za-z0-9_./-]+\.gd:[1-9][0-9]{0,6}\)",lines[i].strip())
        require(m)
        name=m[1]
        code=None
    refs=locations(lines[i],paths)
    require(len(refs)==1 and safe(refs[0][0]))
    return (*refs[0],name,code)


def inspect(source,ref,value):
    path,line,name,fragment=ref
    gd=fragment is None
    require(safe(path) and path.endswith(".gd" if gd else ".py"))
    rows=source.split("\n")
    require(1<=line<=len(rows))
    old=Function(source,gd)
    require(len(old.params)==2 and old.name==name)
    if gd:
        require(old.ret=="int" and all(typ=="int" for _,typ in old.params))
    else:
        require(old.ret!="int")
    a,b=(arg[0] for arg in old.params)
    original=rows[line-1]
    m=re.fullmatch(r"([ \t]+return[ \t]+)"+re.escape(a)+r"[ \t]*/[ \t]*"+re.escape(b)+r"([ \t]*\r?)",original)
    require(m and (gd or fragment==original.strip(" \t\r")))
    require(old.call((8,2))==4)
    try:
        old.call((8,0))
    except ValueError:
        pass
    else:
        raise ValueError("not reproducible")
    intro=f"{path}, wiersz {line}. Dla 8 i 0 mianownik jest zerem. Dla 8 i 2 wynik to 4. "
    if value is None:
        return None,intro+"Sprawdziłem wzór bez uruchamiania projektu. "+HELP
    require(type(value) is int and -999999<=value<=999999)
    rows[line-1]=f"{m[1]}{value} if {b} == 0 else {a} / {b}{m[2]}"
    candidate="\n".join(rows)
    normal=[(8,2),(0,5),(-7,2),(7,-2),(-7,-3)]
    tests=[((x,0),value) for x in (8,0,-6)]+[(args,old.call(args)) for args in normal]
    passed,errors=check(path,candidate,tests)
    require(passed==8 and not errors)
    return candidate,(intro+f"Proponuję zwracać {value} przy zerowym dzielniku. Testy wyrażenia 8/8, "
                      "w tym 5 wyników bez zmiany. Sprawdź różnice i zatwierdź zapis. Nie uruchamiałem projektu.")


def run(w,req):
    mode,log,value=req
    if mode=="help":
        return HELP
    if mode not in ("read","patch"):
        return REFUSE
    if mode=="patch" and (w.pending or w.groups):
        return BUSY
    try:
        inv=w.list_inventory()
        require(not inv["truncated"] and log in inv["files"])
        report=read_bytes(w,log).decode("utf-8")
        ref=location(report,inv["files"])
        path=ref[0]
        source=read_bytes(w,path).decode("utf-8")
        candidate,answer=inspect(source,ref,value)
        require(read_bytes(w,log).decode("utf-8")==report and read_bytes(w,path).decode("utf-8")==source)
        if candidate is not None:
            require(mode=="patch")
            result=w.propose(path,candidate,expected=digest(source.replace("\r\n","\n")))
            w.pending[result["proposal"]]["exact_old"]=digest(source)
        return answer
    except (ValueError,TypeError,SyntaxError,KeyError,UnicodeError,ArithmeticError,OSError,RecursionError):
        return REFUSE
