import os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"bob-python"))
import multi_outline068 as s
from multi_outline_fixture068 import CASES
from scene_goal_fixture068 import CASES as C
from hollow_outline_fixture067 import Q,BAD
qs=[x[1] for x in CASES]+[x[1] for x in C]+[Q,BAD]
proc=subprocess.run(["java","-cp",os.environ["BOB_JAVA_CLASSES"],"pl.localagent.ai.MultiOutline068Parity"],input="\n".join(qs)+"\n",text=True,encoding="utf-8",capture_output=True,check=True)
rows=proc.stdout.splitlines();assert len(rows)==len(qs)
for q,actual in zip(qs,rows):
 expected=s.request(q)
 if expected is None:assert actual=="null"
 else:
  try:
   f,b,a=s.dissect(expected[0]);want=f"{len(f)}:{len(b)}:{a}:{expected[1]}"
  except (ValueError,TypeError,IndexError):want="HOLD"
  assert actual==want,(q,actual,want)
print("PASS actual JVM exact rational area, slab/edge counts and legacy route parity",len(qs))
