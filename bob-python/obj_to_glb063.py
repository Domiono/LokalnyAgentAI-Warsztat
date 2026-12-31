"""Portable local OBJ triangle/planar-convex-quad geometry conversion; no MTL access."""
import base64,io,json,math,re,struct,zipfile
from program_adapters import safe_path
from glb_preview060 import raster,cross,sub,norm,dot
from glb_scene060 import inspect
BAD="Nie przekonwertowałem OBJ. Wymagam statycznej siatki tekstowej do 2 MB, trójkątów lub płaskich wypukłych czworokątów, poprawnych indeksów i spójnych UV. Nie pobieram MTL ani tekstur."
def request(t):
 m=re.fullmatch(r"(?iu)(?:przekonwertuj|zamień|zamien)\s+(?:model\s+)?OBJ\s+([A-Za-z0-9_./-]{1,160}\.obj)\s+na\s+GLB\s+bez\s+materiałów[?!]?",t.strip()) or re.fullmatch(r"(?iu)(?:przekonwertuj|zamien)\s+(?:model\s+)?OBJ\s+([A-Za-z0-9_./-]{1,160}\.obj)\s+na\s+GLB\s+bez\s+materialow[?!]?",t.strip())
 return m[1] if m else None
def numbers(v,n):
 if len(v)!=n or any(not re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?",x) for x in v):raise ValueError(BAD)
 out=tuple(float(x) for x in v)
 if any(not math.isfinite(x) or abs(x)>4000 for x in out):raise ValueError(BAD)
 return out
def refs(token,v,t,n):
 if not re.fullmatch(r"-?[0-9]{1,8}(?:/(?:-?[0-9]{1,8})?(?:/-?[0-9]{1,8})?)?",token) or token.endswith("/"):raise ValueError(BAD)
 a=token.split("/");out=[]
 for i,arr in enumerate((v,t,n)):
  if i>=len(a) or not a[i]:out.append(None);continue
  j=int(a[i]);k=j-1 if j>0 else len(arr)+j
  if j==0 or not 0<=k<len(arr):raise ValueError(BAD)
  out.append(k)
 return out
def parse(body):
 if len(body)>2_000_000 or len(body.splitlines())>50000 or "\x00" in body:raise ValueError(BAD)
 v=[];t=[];n=[];tris=[];uvs=[];has=None
 for raw in body.splitlines():
  p=raw.partition("#")[0].strip().split()
  if not p:continue
  k=p[0];a=p[1:]
  if k=="v":v.append(numbers(a,3))
  elif k=="vt":t.append(numbers(a,2))
  elif k=="vn":n.append(numbers(a,3))
  elif k=="f":
   if len(a) not in (3,4):raise ValueError(BAD)
   ids=[refs(x,v,t,n) for x in a];pts=[v[i[0]] for i in ids]
   if len(set(pts))!=len(pts):raise ValueError(BAD)
   present=all(x[1] is not None for x in ids)
   if any(x[1] is not None for x in ids)!=present or has is not None and has!=present:raise ValueError(BAD)
   has=present;N=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
   if not any(N):raise ValueError(BAD)
   if len(pts)==4:
    span=max(math.dist(a,b) for a in pts for b in pts)
    if abs(dot(sub(pts[3],pts[0]),N))>max(1e-8,span*1e-6):raise ValueError(BAD)
    if any(dot(cross(sub(pts[(i+1)%4],pts[i]),sub(pts[(i+2)%4],pts[(i+1)%4])),N)<=1e-12 for i in range(4)):raise ValueError(BAD)
   for face in ((0,1,2),) if len(pts)==3 else ((0,1,2),(0,2,3)):
    tris.append(tuple(pts[i] for i in face))
    uvs.append(tuple((t[ids[i][1]][0],1-t[ids[i][1]][1]) if present else (0,0) for i in face))
   if len(tris)>12000:raise ValueError(BAD)
  elif k not in ("o","g","s","mtllib","usemtl"):raise ValueError(BAD)
 if not tris:raise ValueError(BAD)
 return tris,uvs,bool(has)
def build(body):
 triangles,uvs,has=parse(body);buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3;rounded=[]
 for tri,uv in zip(triangles,uvs):
  pts=[struct.unpack("<3f",struct.pack("<3f",*p)) for p in tri]
  n=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
  if not any(n):raise ValueError(BAD)
  rounded.append(pts)
  for p,t in zip(pts,uv):
   for j in range(3):low[j]=min(low[j],p[j]);high[j]=max(high[j],p[j])
   buf.extend(struct.pack("<8f",*p,*n,*t))
 count=len(triangles)*3
 attrs={"POSITION":0,"NORMAL":1}
 if has:attrs["TEXCOORD_0"]=2
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))[:3 if has else 2]]
 acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob OBJ geometry conversion"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"obj_geometry"}],"meshes":[{"primitives":[{"attributes":attrs,"material":0,"mode":4}]}],"materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=len(triangles):raise ValueError(BAD)
 png=raster(rounded,"iso")
 report={"triangles":len(triangles),"dimensions_in_obj_units":m["dims"],"uv_preserved_v_flipped":has,"flat_normals_recomputed":True,"materials_omitted":True}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 return b.getvalue(),png,report
def answer(r):
 x,h,z=r["dimensions_in_obj_units"]
 return f"Przekonwertowałem geometrię OBJ na GLB: {r['triangles']} trójkątów, wymiary {x:.3f} × {h:.3f} × {z:.3f} jednostek OBJ. "+("UV zachowane z konwersją osi V. " if r["uv_preserved_v_flipped"] else "Brak UV w źródle. ")+"Normalne płaskie przeliczone, bez materiałów i tekstur; jednostka OBJ niepotwierdzona. Oryginał bez zmian. Pobierz ZIP."
def handle(chat,path):
 try:
  p=safe_path(chat.s.w.root,path,{".obj"})
  with p.open("rb") as f:raw=f.read(2_000_001)
  if len(raw)>2_000_000:raise ValueError(BAD)
  archive,png,r=build(raw.decode("utf-8-sig"))
  return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (OSError,ValueError,TypeError,KeyError,UnicodeError,OverflowError,struct.error):return chat.result(BAD)
