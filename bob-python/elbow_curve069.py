"""Open hollow rectangular elbow swept along a circular arc."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_index_exact065 import pack_raw
from glb_scene060 import inspect
from scene_goal_facts068 import verification
from sketch_glb060 import texture
from sketch_renderer059 import _PERIOD
from model_material067 import COLORS
BAD="Nie utworzyłem zakrzywionego kanału. Podaj szerokość i wysokość światła przekroju, grubość ścian, promień osi oraz kąt zgięcia. Obrys do 4 m, kąt 15–270°, dodatni promień wewnętrzny. Nie zgaduję przekroju ani przeznaczenia."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
HEAD=re.compile(r"(?:zbuduj|stworz|zrob|wymodeluj) (?:mi )?(?:(drewniany|metalowy|kamienny|tkaninowy) )?zakrzywiony kanal prostokatny(?: 3d)?(?:,|:| o)")
P=re.compile(rf"\s*(?:szerokosc|szerokosci) swiatla {N} cm,? (?:wysokosc|wysokosci) swiatla {N} cm,? (?:grubosc|grubosci) scian {N} cm,? (?:promien|promieniu) osi {N} cm,? (?:i )?(?:kat|kacie) zgiecia {N} (?:stopni|stopnie|°)")
MATS={"drewniany":"wood","metalowy":"metal","kamienny":"stone","tkaninowy":"fabric"}
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=HEAD.match(t)
 if not m:return None
 p=P.fullmatch(t[m.end():])
 if not p:return ()
 a=[float(x.replace(",",".")) for x in p.groups()]
 return a[0]/100,a[1]/100,a[2]/100,a[3]/100,a[4],MATS.get(m[1],"solid")
def need(b):
 if not b:raise ValueError(BAD)
def build(cmd):
 need(bool(cmd));w,h,t,R,deg,surface=cmd;A=math.radians(deg);q=R-w/2-t;Q=R+w/2+t
 need(.015<=w<=4 and .015<=h and .015<=t and h+2*t<=4 and q>=.015 and Q<=2 and 15<=deg<=270)
 n=max(8,math.ceil(A/(2*math.acos(1-.001/Q))));need(n<=128)
 def point(rad,a,z):return (0. if abs(rad*math.cos(a))<1e-12 else rad*math.cos(a),z,0. if abs(rad*math.sin(a))<1e-12 else rad*math.sin(a))
 outer=((q,0),(Q,0),(Q,h+2*t),(q,h+2*t));inner=((q+t,t),(Q-t,t),(Q-t,h+t),(q+t,h+t))
 steps=[]
 for i in range(n+1):
  a=A*i/n;steps.append(([point(r,a,z) for r,z in outer],[point(r,a,z) for r,z in inner]))
 m={"id":"kanal_material","color":COLORS.get(surface,[.42,.43,.45]),"roughness":.4 if surface=="metal" else .72 if surface!="solid" else .65,"metallic":.65 if surface=="metal" else 0.,"texture":surface}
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
   j=(k+1)%4;quad([o[k],o[j],O[j],O[k]]);quad([p[k],P[k],P[j],p[j]])
 for k in range(4):
  j=(k+1)%4;o,p=steps[0];quad([o[k],p[k],p[j],o[j]])
  o,p=steps[-1];quad([o[k],o[j],p[j],p[k]])
 expected=n*math.sin(A/n)*R*((w+2*t)*(h+2*t)-w*h)
 vol=actual_area=0.;edges=collections.Counter()
 for a,b,c in triangles:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  v=cross(sub(b,a),sub(c,a));actual_area+=math.sqrt(sum(x*x for x in v))/2
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 need(math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-8) and all(v==1 and edges[y,x]==1 for (x,y),v in edges.items()))
 count=3*len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]};doc={"asset":{"version":"2.0","generator":"Bob rectangular hollow elbow"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"kanal_zakrzywiony"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":m["id"],"pbrMetallicRoughness":pbr}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(payload),"byteStride":32,"target":34962}]}
 if surface!="solid":
  image=texture(m);doc["bufferViews"].append({"buffer":0,"byteOffset":len(payload),"byteLength":len(image)});payload.extend(image);doc["images"]=[{"bufferView":1,"mimeType":"image/png"}];doc["textures"]=[{"source":0}];pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0})
 doc["buffers"]=[{"byteLength":len(payload)}];payload.extend(b"\0"*((-len(payload))%4));glb=pack_raw(doc,payload);metric={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metric);need(metric["triangles"]==len(triangles) and abs(metric["dims"][1]-(h+2*t))<1e-6)
 sagitta=Q*(1-math.cos(A/(2*n)));need(sagitta<=.001)
 report={"clear_width_m":w,"clear_height_m":h,"wall_m":t,"axis_radius_m":R,"angle_deg":deg,"segments":n,"sagitta_m":sagitta,"volume_m3":vol,"surface_area_m2":actual_area,"triangles":len(triangles),"dimensions_m":metric["dims"],"material":surface,"preview":"geometry_only","geometric_watertight":True,"open_ends":True}

 png=raster(triangles,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 blob=out.getvalue();verification("B",blob);return blob,png,report
def answer(r):return f"Utworzyłem zakrzywiony kanał prostokątny o świetle {r['clear_width_m']*100:.2f} × {r['clear_height_m']*100:.2f} cm, ścianach {r['wall_m']*100:.2f} cm, promieniu osi {r['axis_radius_m']*100:.2f} cm i kącie {r['angle_deg']:.2f}°. Oba końce są otwarte, ściany tworzą jedną zamkniętą geometrycznie powierzchnię. Odchylenie łuku do {r['sagitta_m']*1000:.2f} mm. Sprawdziłem rzeczywisty GLB i objętość. ZIP zawiera model oraz podgląd geometrii; nie oceniam przepływu ani nośności."
def handle(chat,text,cmd):
 chat.add("user",text)
 try:
  archive,png,r=build(cmd);from parametric_revision069 import anchor
  return chat.result(answer(r),anchor=anchor("elbow",archive),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
