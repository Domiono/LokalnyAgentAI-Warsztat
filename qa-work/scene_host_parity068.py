"""Generate exact source-fact parity corpus; run Java harness separately."""
import base64,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from scene_goal_fixture068 import CASES
from scene_host_compiler068 import compile_goal,Hold
rows=[]
for _,q,_ in CASES:
 try:p,mode,out,plan=compile_goal(q)
 except (Hold,ValueError,TypeError,KeyError,IndexError):canon="HOLD"
 else:
  if mode=="C":canon="\n".join("|".join((mode,",".join(map(str,pos)),",".join(map(str,sz)))) for mode,pos,sz in out)
  else:canon="\n".join("|".join((color,shape,name,w,d,h,kind,",".join(args),surface)) for color,shape,name,w,d,h,kind,args,surface in out)
 rows.append(base64.b64encode(q.encode()).decode()+"\t"+base64.b64encode(canon.encode()).decode())
assert len(sys.argv)==2
Path(sys.argv[1]).write_text("\n".join(rows))
