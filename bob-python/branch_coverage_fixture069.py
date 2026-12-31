import json
SRC=b'def charge(x):\n if x > 10:\n  return x+1\n return 0\n'
G=b'extends RefCounted\nfunc fee(x: int) -> int:\n if x > 1000:\n  return x+2\n return x\n'
FILES={'charge.py':SRC,'fee.gd':G}
STEPS=[
 ('Zapisz testy w charge.py dla 11 wynik 12 oraz 20 wynik 21','Zaliczone 2/2'),
 ('Sprawdz pokrycie zapisanych testow w charge.py','nowa próba dla 0.'),
 ('Dla tej nowej proby oczekuje 4, zapamietaj','Zaliczone 2/3'),
 ('Powtorz testy w charge.py','Zaliczone 2/3'),
 ('Czego nie obejmuja testy w charge.py','2/2 gałęzi return'),
 ('Zapisz testy w fee.gd dla 2 wynik 2 oraz 10 wynik 10','Zaliczone 2/2'),
 ('Sprawdz pokrycie zapisanych testow w fee.gd','nowa próba dla 1001.'),
 ('Dla tej nowej proby oczekuje 1003, zapamietaj','Zaliczone 3/3'),
 ('Powtorz testy w fee.gd','Zaliczone 3/3'),
 ('Sprawdz pokrycie zapisanych testow w fee.gd','2/2 gałęzi return'),
]
def verify(i,a,raw,proof):
 rows=list(json.loads(raw).values())
 if i==0:proof['old']=rows[0];proof['raw']=raw
 if i==1:assert raw==proof['raw'] and 'oczekiwany wynik?' in a
 if i==2:
  assert rows[0][1]==proof['old'][1]+[['0','4']] and rows[0][2]==3 and '2/2 gałęzi return' in a
  proof['raw']=raw
 if i in (3,4):assert raw==proof['raw']
 if i==5:proof['raw']=raw;proof['first']=rows[0];proof['second']=rows[1]
 if i==6:assert raw==proof['raw']
 if i==7:
  assert rows[0]==proof['first'] and rows[1][1]==proof['second'][1]+[['1001','1003']] and rows[1][2]==7
  proof['raw']=raw
 if i in (8,9):assert raw==proof['raw']
