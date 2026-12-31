"""Parametric helical solid ribbon, bounded geometry and turn clearance."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_index_exact065 import pack_raw
from glb_scene060 import inspect
from scene_goal_facts068 import verification
from sketch_glb060 import texture
from sketch_renderer059 import _PERIOD
from model_material067 import COLORS
BAD="Nie utworzyłem spiralnej pochylni. Podaj promień wewnętrzny, szerokość, kąt obrotu, wznios i pionową grubość. Wymiary muszą mieścić się w 4 m, kąt do 720°, a kolejne zwoje nie mogą się przecinać. Nie oceniam bezpieczeństwa użytkowania ani nośności."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
HEAD=re.compile(r"(?:zbuduj|stworz|zrob|wymodeluj) (?:mi )?(?:(drewniana|metalowa|kamienna|tkaninowa) )?(?:spiralna pochylnie|pochylnie spiralna)(?: 3d)?(?:,|:| o)")
P=re.compile(rf"\s*(?:promien|promieniu) wewnetrzn(?:y|ym) {N} cm,? (?:szerokosc|szerokosci) {N} cm,? (?:obrot|obrocie|kat obrotu) {N} (?:stopni|stopnie|°),? (?:wznios|wzniosie) {N} cm,? (?:i )?(?:grubosc|grubosci)(?: pionowa| pionowej)? {N} cm")
MATS={"drewniana":"wood","metalowa":"metal","kamienna":"stone","tkaninowa":"fabric"}
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=HEAD.match(t)
 if not m:return None
 p=P.fullmatch(t[m.end():])
 if not p:return ()
 a=[float(x.replace(",",".")) for x in p.groups()]
 return a[0]/100,a[1]/100,a[2],a[3]/100,a[4]/100,MATS.get(m[1],"solid")
def need(b):
 if not b:raise ValueError(BAD)
def build(cmd):
 need(bool(cmd));r,w,deg,h,t,surface=cmd;R=r+w;A=math.radians(deg)
 need(.05<=r and .015<=w and R<=2 and 15<=deg<=720 and .015<=h and .015<=t and h+t<=4)
 n=max(8,math.ceil(A/(2*math.acos(1-.001/R))));need(n<=256)
 # Any overlapping angular projections of different turns are separated by
 # pitch minus two conservative segment-height uncertainties and thickness.
 pitch=h*360/deg;clearance=pitch-t-2*h/n
 if deg>=360:need(clearance>=.015)
 def point(rad,a,z):return (0. if abs(rad*math.cos(a))<1e-12 else rad*math.cos(a),z,0. if abs(rad*math.sin(a))<1e-12 else rad*math.sin(a))
 steps=[]
 for i in range(n+1):
  a=A*i/n;z=h*i/n;steps.append((point(r,a,z),point(r,a,z+t),point(R,a,z),point(R,a,z+t)))
 m={"id":"pochylnia_material","color":COLORS.get(surface,[.42,.43,.45]),"roughness":.4 if surface=="metal" else .72 if surface!="solid" else .65,"metallic":.65 if surface=="metal" else 0.,"texture":surface}
 period=_PERIOD[surface];triangles=[];payload=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def quad(pts):
  for ids in ((0,1,2),(0,2,3)):
   ps=[struct.unpack("<3f",struct.pack("<3f",*pts[i])) for i in ids];normal=norm(cross(sub(ps[1],ps[0]),sub(ps[2],ps[0])));need(any(normal));axis=max(range(3),key=lambda j:abs(normal[j]));a,b=(axis+1)%3,(axis+2)%3
   for p in ps:
    for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
    payload.extend(struct.pack("<8f",*p,*normal,p[a]/period[0],p[b]/period[1]*(1 if normal[axis]>0 else -1)))
   triangles.append(ps)
 for i,(a,b,c,e) in enumerate(steps[:-1]):
  A1,B,C,E=steps[i+1];quad([b,B,E,e]);quad([a,c,C,A1]);quad([a,A1,B,b]);quad([e,E,C,c])
 a,b,c,e=steps[0];quad([a,b,e,c]);a,b,c,e=steps[-1];quad([a,c,e,b])
 # Projected annular polygon times constant vertical thickness.
 expected=n/2*math.sin(A/n)*(R*R-r*r)*t
 vol=actual_area=0.;edges=collections.Counter()
 for a,b,c in triangles:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  v=cross(sub(b,a),sub(c,a));actual_area+=math.sqrt(sum(x*x for x in v))/2
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 need(math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-8) and all(v==1 and edges[y,x]==1 for (x,y),v in edges.items()))
 count=3*len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]};doc={"asset":{"version":"2.0","generator":"Bob helical ribbon"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"pochylnia_spiralna"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":m["id"],"pbrMetallicRoughness":pbr}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(payload),"byteStride":32,"target":34962}]}
 if surface!="solid":
  image=texture(m);doc["bufferViews"].append({"buffer":0,"byteOffset":len(payload),"byteLength":len(image)});payload.extend(image);doc["images"]=[{"bufferView":1,"mimeType":"image/png"}];doc["textures"]=[{"source":0}];pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0})
 doc["buffers"]=[{"byteLength":len(payload)}];payload.extend(b"\0"*((-len(payload))%4));glb=pack_raw(doc,payload);metric={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metric);need(metric["triangles"]==len(triangles) and abs(metric["dims"][1]-(h+t))<1e-6)
 sagitta=R*(1-math.cos(A/(2*n)));need(sagitta<=.001)
 report={"inner_radius_m":r,"width_m":w,"angle_deg":deg,"rise_m":h,"vertical_thickness_m":t,"segments":n,"sagitta_m":sagitta,"turn_pitch_m":pitch,"conservative_turn_clearance_m":clearance if deg>=360 else None,"volume_m3":vol,"surface_area_m2":actual_area,"triangles":len(triangles),"dimensions_m":metric["dims"],"material":surface,"preview":"geometry_only","geometric_watertight":True}

 png=raster(triangles,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 blob=out.getvalue();verification("B",blob);return blob,png,report
def answer(r):return f"Utworzyłem spiralną pochylnię o promieniu wewnętrznym {r['inner_radius_m']*100:.2f} cm, szerokości {r['width_m']*100:.2f} cm, obrocie {r['angle_deg']:.2f}°, wzniosie {r['rise_m']*100:.2f} cm i grubości pionowej {r['vertical_thickness_m']*100:.2f} cm. Odchylenie łuku do {r['sagitta_m']*1000:.2f} mm. Sprawdziłem zamkniętą powierzchnię, objętość i brak przecięcia zwojów. GLB oraz podgląd geometrii w ZIP. To geometria, nie ocena nośności ani bezpieczeństwa użytkowania."
def handle(chat,text,cmd):
 chat.add("user",text)
 try:
  archive,png,r=build(cmd);from parametric_revision069 import anchor
  return chat.result(answer(r),anchor=anchor("helix",archive),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
