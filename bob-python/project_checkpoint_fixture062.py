import hashlib
BEFORE={"a.py":b"print(1)\n","b.gd":b"extends Node\n","c.py":b"print(3)\n"}
AFTER={"a.py":b"print(2)\n","c.py":BEFORE["c.py"],"new.py":b"print(4)\n"}
EXPECTED=("dodane 1, usunięte 1, zmienione 1, bez zmian 1","Dodane: new.py","Usunięte: b.gd","Zmienione: a.py")
def verify(state):
 import project_checkpoint062 as c
 d=c.load(state)
 assert len(d)==1 and next(iter(d.values()))=={k:hashlib.sha256(v).hexdigest() for k,v in BEFORE.items()}
 return list(next(iter(d.values())))
