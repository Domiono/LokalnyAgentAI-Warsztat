from godot_startup_fixture062 import FILES as ORIGINAL
FILES=dict(ORIGINAL)
FILES["child.gd"]+=b'const LOST = preload("res://lost.tres")\n'
AFTER=dict(FILES)
AFTER["child.gd"]=ORIGINAL["child.gd"]
AFTER["missing.tres"]=b'[gd_resource type="Resource" format=3]\n[resource]\n'
def verify(raw):
 import json
 d=json.loads(raw)
 assert len(d)==1
 rows=next(iter(d.values()))["rows"]
 assert len(rows)==3
 status={r[1].split(": ",1)[1]:r[2] for r in rows}
 assert status=={"missing.tres":True,"lost.tres":False,"missing_base.gd":False},status
