"""Bounded CSV structural check; never show cell contents or execute formulas."""
import re
from program_adapters import safe_path
def request(text):
    m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz)\s+(?:strukturę|strukture|kolumny|poprawność|poprawnosc)\s+csv\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.csv)[?!]?",text.strip())
    return m[1] if m else None
def parse(text,sep):
    text=text.removeprefix("\ufeff").replace("\r\n","\n").replace("\r","\n")
    rows=[];row=[];field=[];state=0
    def add_cell():
        nonlocal field,state
        row.append("".join(field));field=[];state=0
        if len(row)>128:raise ValueError("Too many columns")
    def add_row():
        nonlocal row
        add_cell();rows.append(row);row=[]
        if len(rows)>1001:raise ValueError("Too many records")
    for ch in text:
        if state==2:
            if ch=='"':state=3
            else:field.append(ch)
        elif state==3 and ch=='"':field.append('"');state=2
        elif ch==sep:add_cell()
        elif ch=="\n":add_row()
        elif ch=='"' and state==0:state=2
        elif state==3 or ch=='"':raise ValueError("Unexpected quote")
        else:field.append(ch);state=1
    if state==2:raise ValueError("Unclosed quote")
    if row or field or state!=0:add_row()
    return rows
def report(text):
    candidates=[]
    for sep in (",",";","\t"):
        try:rows=parse(text,sep)
        except ValueError:continue
        if rows and len(rows[0])>1:candidates.append((sep,rows))
    if len(candidates)!=1:return "Nie potwierdziłem jednoznacznego, poprawnego CSV z przecinkiem, średnikiem lub tabulatorem (limit 1000 rekordów i 128 kolumn). Nie zgaduję separatora."
    sep,rows=candidates[0];header=rows[0];width=len(header);seen=set();dupes=empty=0
    for cell in header:
        key=cell.strip().lower()
        if not key:empty+=1
        elif key in seen:dupes+=1
        else:seen.add(key)
    bad=[i for i,row in enumerate(rows[1:],2) if len(row)!=width]
    names={",":"przecinek",";":"średnik","\t":"tabulator"}
    out=f"CSV: separator {names[sep]}; kolumny {width}; rekordy danych {len(rows)-1}; puste nagłówki {empty}; powtórzone nagłówki {dupes}; rekordy o innej liczbie kolumn {len(bad)}."
    if bad:out+="\nNumery rekordów z niezgodną liczbą kolumn: "+", ".join(map(str,bad[:8]))+(" i dalsze" if len(bad)>8 else "")+"."
    return out+"\nPierwszy rekord traktuję jako nagłówek. Nie pokazuję wartości pól, nie wykonuję formuł i nie zmieniam pliku."
def run(w,path):
    p=safe_path(w.root,path,{".csv"})
    with p.open("rb") as f:raw=f.read(80001)
    if len(raw)>80000:raise ValueError("CSV za duży.")
    return report(raw.decode("utf-8","strict"))
