import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"bob-python"))
import radial_goal068 as r
from radial_goal_fixture068 import CASES
from scene_goal_fixture068 import CASES as C
from glb_lathe_fixture063 import Q,BAD
qs=[x[1] for x in CASES]+[x[1] for x in C]+[Q,BAD]
proc=subprocess.run(["java","-cp",os.environ["BOB_JAVA_CLASSES"],"pl.localagent.ai.RadialGoal068Parity"],input="\n".join(qs)+"\n",text=True,encoding="utf-8",capture_output=True,check=True)
rows=proc.stdout.splitlines();assert len(rows)==len(qs)
for q,actual in zip(qs,rows):
 expected=r.request(q)
 if expected is None:assert actual=="null"
 elif not expected:assert actual=="9ca0a6"
 else:
  color,*p=actual.split(";");assert color==expected[1] and [tuple(map(float,x.split(","))) for x in p]==expected[0],(q,actual,expected)
print("PASS actual JVM radial request parity",len(qs))
