import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"bob-python"))
import world_pbr068 as p
from world_pbr_fixture068 import CASES
from glb_pbr_bind_fixture065 import Q,BAD
qs=[x[1] for x in CASES]+[Q,BAD]
proc=subprocess.run(["java","-cp",os.environ["BOB_JAVA_CLASSES"],"pl.localagent.ai.WorldPbr068Parity"],input="\n".join(qs)+"\n",text=True,encoding="utf-8",capture_output=True,check=True)
rows=proc.stdout.splitlines();assert len(rows)==len(qs)
for q,actual in zip(qs,rows):
 expected=p.request(q);assert actual==("|".join(expected) if expected is not None else "null")
print("PASS actual JVM metric world dimensions, true 25cm UV, shear held and request parity",len(qs))
