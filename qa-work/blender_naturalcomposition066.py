import bpy,json,sys,math
from pathlib import Path
p=Path(sys.argv[-1])
for i in (1,2):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(p/f"model{i}.glb"))
 ms={o.name:o for o in bpy.context.scene.objects if o.type=="MESH"};b={}
 for name,o in ms.items():
  pts=[o.matrix_world@v.co for v in o.data.vertices];b[name]=[[min(x[k] for x in pts) for k in range(3)],[max(x[k] for x in pts) for k in range(3)]]
  assert o.data.uv_layers.active is not None
 faces=sum(len(o.data.polygons) for o in ms.values());dim=[max(x[1][k] for x in b.values())-min(x[0][k] for x in b.values()) for k in range(3)]
 def close(a,b):return abs(a-b)<1e-6
 if i==1:
  assert faces==348 and len(ms)==8 and all(close(a,v) for a,v in zip(dim,(.8,.5,.86)))
  for k in range(1,5):assert close(b[f"noga_{k}"][0][2],0) and close(b[f"noga_{k}"][1][2],b["blat"][0][2])
  for k in range(1,4):assert close(b[f"kubek_{k}"][0][2],b["blat"][1][2])
 else:
  assert faces==2136 and len(ms)==6 and all(close(a,v) for a,v in zip(dim,(.6,.4,.15)))
  for k in range(1,5):
   a=b[f"ozdoba_{k}"];assert close(a[0][2],b["platforma"][1][2]) and close(math.hypot((a[1][0]+a[0][0])/2,(a[1][1]+a[0][1])/2),.1)
 assert len(bpy.data.images)==2
 print("PROOF",json.dumps({"model":i,"parts":len(ms),"faces":faces,"dimensions_m":dim,"images":[list(x.size) for x in bpy.data.images],"bounds":b}))
