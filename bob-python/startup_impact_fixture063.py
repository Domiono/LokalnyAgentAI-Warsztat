import hashlib
from godot_startup_fixture062 import FILES as ORIGINAL
BEFORE=dict(ORIGINAL)
BEFORE.update({"missing_base.gd":b"extends Node\n","unrelated.py":b"print(1)\n"})
AFTER=dict(BEFORE)
del AFTER["missing_base.gd"]
AFTER["child.gd"]+=b'const NEW = preload("res://new.gd")\n'
AFTER["new.gd"]=b"extends Node\n"
AFTER["unrelated.py"]=b"print(2)\n"
EXPECTED="osiągalne dodane/zmienione 2, usunięte z brakującym odwołaniem 1, pozostałe niepotwierdzone 1"
def verify(raw):
 import project_checkpoint062 as cp
 d=cp.load(raw)
 assert len(d)==1 and next(iter(d.values()))=={k:hashlib.sha256(v).hexdigest() for k,v in BEFORE.items() if cp.eligible(k)}
