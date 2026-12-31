import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"bob-python"))
import mesh_pivot068 as p
from mesh_pivot_fixture068 import CASES
qs=[x[1] for x in CASES]+["Dopasuj model GLB plik.glb do wysokości 150 cm"]
proc=subprocess.run(["java","-cp",os.environ["BOB_JAVA_CLASSES"],"pl.localagent.ai.MeshPivot068Parity"],input="\n".join(qs)+"\n",text=True,encoding="utf-8",capture_output=True,check=True)
rows=proc.stdout.splitlines();assert len(rows)==len(qs)
for q,actual in zip(qs,rows):
 expected=p.request(q);assert actual==("|".join(expected) if expected is not None else "null")
print("PASS actual JVM pivot local placement and compensating affine point math, route parity",len(qs))
