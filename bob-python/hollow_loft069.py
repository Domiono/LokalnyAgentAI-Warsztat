"""Hollow rectangular loft through explicit independently sized cross sections."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_index_exact065 import pack_raw
from glb_scene060 import inspect
from scene_goal_facts068 import verification
from sketch_glb060 import texture
from sketch_renderer059 import _PERIOD
from model_material067 import COLORS
BAD="Nie utworzyłem pustej bryły z przekrojów. Podaj grubość ścian i 2–8 prostokątnych przekrojów o rosnących wysokościach od 0 cm, szerokość i głębokość światła oraz ewentualnie środek X/Z. Obrys do 4 m. Grubość mierzona w płaszczyźnie przekroju, nie prostopadle do pochyłej ściany."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
S=r"(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)"
HEAD=re.compile(rf"(?:zbuduj|stworz|utworz|zrob) (?:mi )?(?:(drewniana|metalowa|kamienna|tkaninowa) )?pusta bryle z prostokatnych przekrojow:\s*grubosc scian {N} cm;")
ROW=re.compile(rf"na (?:wysokosci )?{N} cm,? swiatlo {N}\s*(?:x|×|na)\s*{N} cm(?:,? srodek {S}\s*/\s*{S} cm)?")
MATS={"drewniana":"wood","metalowa":"metal","kamienna":"stone","tkaninowa":"fabric"}
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=HEAD.match(t)
 if not m:return None
 rows=[]
 for line in t[m.end():].split(";"):
  p=ROW.fullmatch(line.strip())
  if not p:return ()
  rows.append([float(x.replace(",","."))/100 if x is not None else 0. for x in p.groups()])
 return float(m[2].replace(",","."))/100,rows,MATS.get(m[1],"solid")
def need(b):
 if not b:raise ValueError(BAD)
def build(cmd):
 need(bool(cmd));t,rows,surface=cmd;need(.015<=t<=1 and 2<=len(rows)<=8 and rows[0][0]==0)
 steps=[]
 def ring(y,w,d,x,z):return [(x+w/2,y,z-d/2),(x+w/2,y,z+d/2),(x-w/2,y,z+d/2),(x-w/2,y,z-d/2)]
 for i,(y,w,d,x,z) in enumerate(rows):
  need(0<=y<=4 and .015<=w<=4 and .015<=d<=4 and abs(x)+w/2+t<=2 and abs(z)+d/2+t<=2 and (i==0 or y-rows[i-1][0]>=.015))
  steps.append((ring(y,w+2*t,d+2*t,x,z),ring(y,w,d,x,z)))
 m={"id":"pusta_bryla_material","color":COLORS.get(surface,[.42,.43,.45]),"roughness":.4 if surface=="metal" else .72 if surface!="solid" else .65,"metallic":.65 if surface=="metal" else 0.,"texture":surface}
 period=_PERIOD[surface];triangles=[];payload=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def quad(pts):
  for ids in ((0,1,2),(0,2,3)):
   ps=[struct.unpack("<3f",struct.pack("<3f",*pts[i])) for i in ids];normal=norm(cross(sub(ps[1],ps[0]),sub(ps[2],ps[0])));need(any(normal));axis=max(range(3),key=lambda j:abs(normal[j]));a,b=(axis+1)%3,(axis+2)%3
   for p in ps:
    for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
    payload.extend(struct.pack("<8f",*p,*normal,p[a]/period[0],p[b]/period[1]*(1 if normal[axis]>0 else -1)))
   triangles.append(ps)
 for i,(o,p) in enumerate(steps[:-1]):
  O,P=steps[i+1]
  for k in range(4):
   j=(k+1)%4;quad([o[k],O[k],O[j],o[j]]);quad([p[k],p[j],P[j],P[k]])
 for k in range(4):
  j=(k+1)%4;o,p=steps[0];quad([o[k],o[j],p[j],p[k]])
  o,p=steps[-1];quad([o[k],p[k],p[j],o[j]])
 # Cross-sectional material area is linear in width and depth when wall
 # thickness in each cross-section is fixed; trapezoid integration exact.
 areas=[2*t*(w+d)+4*t*t for y,w,d,x,z in rows]
 expected=sum((rows[i+1][0]-rows[i][0])*(areas[i]+areas[i+1])/2 for i in range(len(rows)-1))
 vol=actual_area=0.;edges=collections.Counter()
 for a,b,c in triangles:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  v=cross(sub(b,a),sub(c,a));actual_area+=math.sqrt(sum(x*x for x in v))/2
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 need(math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-8) and all(v==1 and edges[y,x]==1 for (x,y),v in edges.items()))
 count=3*len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]};doc={"asset":{"version":"2.0","generator":"Bob rectangular hollow loft"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"pusta_bryla_przekroje"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":m["id"],"pbrMetallicRoughness":pbr}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(payload),"byteStride":32,"target":34962}]}
 if surface!="solid":
  image=texture(m);doc["bufferViews"].append({"buffer":0,"byteOffset":len(payload),"byteLength":len(image)});payload.extend(image);doc["images"]=[{"bufferView":1,"mimeType":"image/png"}];doc["textures"]=[{"source":0}];pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0})
 doc["buffers"]=[{"byteLength":len(payload)}];payload.extend(b"\0"*((-len(payload))%4));glb=pack_raw(doc,payload);metric={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metric);need(metric["triangles"]==len(triangles) and abs(metric["dims"][1]-rows[-1][0])<1e-6)
 report={"sections_m":rows,"wall_m":t,"wall_measurement":"cross_section","default_center":"0/0","volume_m3":vol,"surface_area_m2":actual_area,"triangles":len(triangles),"dimensions_m":metric["dims"],"material":surface,"preview":"geometry_only","geometric_watertight":True,"open_ends":True}

 png=raster(triangles,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 blob=out.getvalue();verification("B",blob);return blob,png,report
def answer(r):return f"Utworzyłem pustą bryłę z {len(r['sections_m'])} prostokątnych przekrojów, o grubości ścian {r['wall_m']*100:.2f} cm mierzonej w płaszczyźnie każdego przekroju. Końce są otwarte, środki bez podanej pozycji to 0/0. Sprawdziłem rzeczywistą zamkniętą geometrycznie powierzchnię i objętość materiału. ZIP zawiera GLB oraz podgląd geometrii. Nie oceniam nośności."
def handle(chat,text,cmd):
 chat.add("user",text)
 try:
  archive,png,r=build(cmd);from parametric_revision069 import anchor
  return chat.result(answer(r),anchor=anchor("loft",archive),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
