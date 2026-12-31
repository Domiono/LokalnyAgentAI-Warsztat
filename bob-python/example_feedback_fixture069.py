import json
from example_feedback069 import HOLD,DIFFERENT
SRC=b'def f(x,y):\n return x + y\n'
FILES={'f.py':SRC,'g.py':SRC}
SEED='Zapisz testy w f.py dla 2 i 3 wynik 5 oraz 4 i 4 wynik 10 oraz 5 i 6 wynik 9 oraz 1 i 2 wynik 3'
STEPS=[
 (SEED,'Zaliczone 2/4'),
 ('Nie, oczekiwany wynik tej proby to 8','Nie zapamiętałem korekty'),
 ('W probie 2 oczekiwany wynik to 7, zapamietaj','Podany wynik nie jest obecnie potwierdzony'),
 ('W probie 2 oczekiwany wynik to 8, zapamietaj','Zaliczone 3/4'),
 ('Nie, oczekiwany wynik tej proby to 11','Zaliczone 4/4'),
 ('Powtorz testy w f.py','Zaliczone 4/4'),
 (SEED.replace('f.py','g.py'),'Zaliczone 2/4'),
 ('W probie 2 oczekiwany wynik to 8, zapamietaj','Nie zapamiętałem korekty'),
]
def verify(i,a,raw,proof):
 data=json.loads(raw);v=list(data.values())
 if i==0:proof.update(raw=raw,old=v[0][1]);assert len(v)==1
 if i in (1,2):assert raw==proof['raw'];assert a==(HOLD if i==1 else DIFFERENT)
 if i==3:assert v[0][1][1]==['4','4','8'] and v[0][1][2]==['5','6','9'] and v[0][2]&7==3;proof['raw']=raw
 if i==4:assert v[0][1]==[proof['old'][0],['4','4','8'],['5','6','11'],proof['old'][3]] and v[0][2]==15;proof['raw']=raw
 if i==5:assert raw==proof['raw']
 if i==6:assert len(v)==2;proof['raw']=raw
 if i==7:assert raw==proof['raw'] and a==HOLD
