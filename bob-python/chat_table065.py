"""Model-free analysis of small explicitly pasted local tables, never uploaded."""
import re
from fractions import Fraction
from csv_check053 import parse
from natural_chat import fold
from text_workshop065 import digest,valid
from chat_calculator065 import fmt,number
BAD="Nie potwierdziłem poprawnej tabeli: jeden nagłówek, unikalne nazwy, pierwszy słupek to etykiety, reszta to liczby; wiersze muszą mieć tyle samo kolumn. Niczego nie oszacowałem."
HOLD="Nie mam potwierdzonej tabeli w bieżącym kontekście. Wklej ją ponownie po „Dane do analizy:”."
INVALID="[Nieprawidłowa tabela lokalna pominięta]"
LABEL=re.compile(r"[A-Za-z0-9ąćęłńóśźżĄĆĘŁŃÓŚŹŻ_ -]{1,60}")
IMPORT=re.compile(r"(?isu)^dane do analizy:\s*(.*)$")
def request(text):
    if not isinstance(text,str):return None
    m=IMPORT.fullmatch(text.strip())
    if m:return ("import",m[1],None)
    m=re.fullmatch(r"(?iu)(?:podsumuj|policz statystyki) kolumn(?:ę|e) ([A-Za-z0-9ąćęłńóśźżĄĆĘŁŃÓŚŹŻ_ -]{1,60}) z (?:wklejonej tabeli|wklejonych danych)[.!?]?",text.strip())
    if m:return ("summary",m[1].strip(),None)
    m=re.fullmatch(r"(?iu)porównaj sumy kolumn ([^;\n]{1,60}) i ([^;\n]{1,60}) z wklejonej tabeli[.!?]?",text.strip()) or re.fullmatch(r"(?iu)porownaj sumy kolumn ([^;\n]{1,60}) i ([^;\n]{1,60}) z wklejonej tabeli[.!?]?",text.strip())
    if m and all(LABEL.fullmatch(s.strip()) for s in m.groups()):return ("compare",m[1].strip(),m[2].strip())
    return None
def table(raw):
    if not valid(raw):raise ValueError
    if " | " in raw:
        if "\n" in raw or "\r" in raw:raise ValueError
        raw=raw.replace(" | ","\n")
    candidates=[]
    for sep in (";","\t"):
        try:rows=parse(raw,sep)
        except ValueError:continue
        if rows and len(rows[0])>1:candidates.append(rows)
    if len(candidates)!=1:raise ValueError
    rows=candidates[0];header=[s.strip() for s in rows[0]]
    if not 2<=len(header)<=10 or not 1<=len(rows)-1<=100 or not all(LABEL.fullmatch(s) for s in header) or len({fold(x) for x in header})!=len(header):raise ValueError
    out=[];labels=set()
    for r in rows[1:]:
        if len(r)!=len(header) or not LABEL.fullmatch(r[0].strip()) or fold(r[0]) in labels:raise ValueError
        labels.add(fold(r[0]));out.append((r[0].strip(),[number(x.strip()) for x in r[1:]]))
    return header,out
def retained(chat,a):
    if not isinstance(a,dict) or a.get("kind")!="chat_table065" or not re.fullmatch(r"[a-f0-9]{64}",str(a.get("digest065",""))):return None
    floor=chat.db.execute("SELECT COALESCE(MAX(id),0) FROM chat_messages WHERE context_reset=1").fetchone()[0]
    for (text,) in chat.db.execute("SELECT content FROM chat_messages WHERE id>? AND role='user' ORDER BY id DESC LIMIT 40",(floor,)):
        cmd=request(text)
        if cmd and cmd[0]=="import" and digest(cmd[1])==a["digest065"]:
            try:return table(cmd[1])
            except (ValueError,TypeError,ArithmeticError):return None
    return None
def report(data,cmd):
    header,rows=data
    mode,x,y=cmd
    cols={fold(h):i for i,h in enumerate(header[1:])}
    i=cols.get(fold(x));j=cols.get(fold(y)) if y else None
    if i is None or mode=="compare" and (j is None or i==j):return "Nie znalazłem jednej wskazanej kolumny liczbowej. Dostępne: "+", ".join(header[1:])+"."
    vals=[r[1][i] for r in rows];total=sum(vals,Fraction(0));n=len(vals)
    if mode=="summary":
        return f"Kolumna {header[i+1]}: {n} pełnych rekordów. Suma: {fmt(total)}; średnia: {fmt(total/n)}; minimum: {fmt(min(vals))}; maksimum: {fmt(max(vals))}. Wyłącznie wklejone dane, obliczenie lokalne."
    secondary=sum((r[1][j] for r in rows),Fraction(0))
    return f"Suma {header[i+1]}: {fmt(total)}; suma {header[j+1]}: {fmt(secondary)}; różnica pierwszej minus druga: {fmt(total-secondary)}. Na podstawie tych samych {n} pełnych rekordów, bez innych danych."
def handle(chat,text,cmd,a):
    if cmd[0]=="import":
        try:header,rows=table(cmd[1])
        except (ValueError,TypeError,ArithmeticError):
            chat.add("user",INVALID);return chat.result(BAD)
        chat.add("user",text)
        return chat.result(f"Potwierdziłem lokalną tabelę: {len(rows)} pełnych rekordów, kolumny liczbowe: "+", ".join(header[1:])+". Napisz np. „Podsumuj kolumnę "+header[1]+" z wklejonej tabeli”. Tabela pozostaje w historii lokalnej.",anchor={"kind":"chat_table065","digest065":digest(cmd[1])})
    data=retained(chat,a)
    chat.add("user",text)
    if data is None:return chat.result(HOLD)
    return chat.result(report(data,cmd),anchor={"kind":"chat_table065","digest065":a["digest065"]})
