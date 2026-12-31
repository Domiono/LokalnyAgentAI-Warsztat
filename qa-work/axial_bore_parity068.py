import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"bob-python"))
import axial_bore068 as s
from axial_bore_fixture068 import CASES
from scene_goal_fixture068 import CASES as C
from radial_goal_fixture068 import CASES as R
from glb_tube_fixture064 import Q,BAD
qs=[x[1] for x in CASES]+[x[1] for x in C]+[x[1] for x in R]+[Q,BAD]
proc=subprocess.run(["java","-cp",os.environ["BOB_JAVA_CLASSES"],"pl.localagent.ai.AxialBore068Parity"],input="\n".join(qs)+"\n",text=True,encoding="utf-8",capture_output=True,check=True)
rows=proc.stdout.splitlines();assert len(rows)==len(qs)
for q,actual in zip(qs,rows):
 expected=s.request(q)
 if expected is None:assert actual=="null"
 elif not expected:assert actual=="9ca0a6"
 else:
  color,*p=actual.split(";");assert color==expected[1] and [tuple(map(float,x.split(","))) for x in p]==expected[0],(q,actual,expected)
print("PASS actual JVM axial bore request parity",len(qs))
