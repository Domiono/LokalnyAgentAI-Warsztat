"""Parametric extruded semicircular arc with true radial thickness and open span."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_index_exact065 import pack_raw
from glb_scene060 import inspect
from scene_goal_facts068 import verification
from sketch_glb060 import texture
from sketch_renderer059 import _PERIOD
from model_material067 import COLORS
BAD="Nie utworzyłem łuku półkolistego. Podaj szerokość światła otworu, wysokość prostych boków (może być 0 cm), grubość promieniową i głębokość. Zewnętrzny obrys musi mieścić się w 4 m; nie zgaduję dodatkowych wymiarów ani nośności."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
HEAD=re.compile(r"(?:zbuduj|stworz|zrob|wymodeluj) (?:mi )?(?:(drewniany|metalowy|kamienny|tkaninowy) )?luk polkolisty(?: 3d)?(?:,|:| o)")
P=re.compile(rf"\s*(?:szerokosc|szerokosci) (?:swiatla )?otworu {N} cm,? (?:wysokosc|wysokosci) prostych bokow {N} cm,? (?:grubosc|grubosci)(?: promieniowa)? {N} cm,? (?:i )?(?:glebokosc|glebokosci) {N} cm")
MATS={"drewniany":"wood","metalowy":"metal","kamienny":"stone","tkaninowy":"fabric"}
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=HEAD.match(t)
 if not m:return None
 p=P.fullmatch(t[m.end():])
 if not p:return ()
 return (*[float(x.replace(",","."))/100 for x in p.groups()],MATS.get(m[1],"solid"))
def need(b):
 if not b:raise ValueError(BAD)
def build(cmd):
 need(bool(cmd));w,l,t,d,surface=cmd;r=w/2;R=r+t
 need(.10<=w and 0<=l and .015<=t and .015<=d<=4 and 2*R<=4 and l+R<=4)
 # Even sections put an exact vertex at the crown. Outer sagitta ≤1 mm.
 n=max(16,2*math.ceil(math.pi/(4*math.acos(1-.001/R))));need(n<=96)
 stations=[]
 if l>0:stations.append(((-r,0),(-R,0)))
 for i in range(n+1):
  a=math.pi*(1-i/n);stations.append(((r*math.cos(a),l+r*math.sin(a)),(R*math.cos(a),l+R*math.sin(a))))
 if l>0:stations.append(((r,0),(R,0)))
 # Snap springline and crown, avoid negative near-zero rounding.
 def point(q,z):return (0. if abs(q[0])<1e-12 else q[0],0. if abs(q[1])<1e-12 else q[1],z)
 steps=[(point(a,-d/2),point(a,d/2),point(b,-d/2),point(b,d/2)) for a,b in stations]
 m={"id":"luk_material","color":COLORS.get(surface,[.42,.43,.45]),"roughness":.4 if surface=="metal" else .72 if surface!="solid" else .65,"metallic":.65 if surface=="metal" else 0.,"texture":surface}
 period=_PERIOD[surface];triangles=[];payload=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def quad(pts):
  for ids in ((0,1,2),(0,2,3)):
   ps=[struct.unpack("<3f",struct.pack("<3f",*pts[i])) for i in ids];normal=norm(cross(sub(ps[1],ps[0]),sub(ps[2],ps[0])));need(any(normal));axis=max(range(3),key=lambda j:abs(normal[j]));a,b=(axis+1)%3,(axis+2)%3
   for p in ps:
    for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
    payload.extend(struct.pack("<8f",*p,*normal,p[a]/period[0],p[b]/period[1]*(1 if normal[axis]>0 else -1)))
   triangles.append(ps)
 for i,(a,b,c,e) in enumerate(steps[:-1]):
  A,B,C,E=steps[i+1];quad([b,B,E,e]);quad([a,c,C,A]);quad([a,A,B,b]);quad([e,E,C,c])
 a,b,c,e=steps[0];quad([b,e,c,a]);a,b,c,e=steps[-1];quad([a,c,e,b])
 # Polygonal arc area and exact prism volume/surface, plus independent edge pairing.
 area=2*t*l+n/2*math.sin(math.pi/n)*(R*R-r*r);expected=area*d
 perimeter=2*(2*l+t)+2*n*math.sin(math.pi/(2*n))*(r+R);expected_area=2*area+perimeter*d
 vol=actual_area=0.;edges=collections.Counter()
 for a,b,c in triangles:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  v=cross(sub(b,a),sub(c,a));actual_area+=math.sqrt(sum(x*x for x in v))/2
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 need(math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-8) and math.isclose(actual_area,expected_area,rel_tol=1e-6,abs_tol=1e-8) and all(v==1 and edges[y,x]==1 for (x,y),v in edges.items()))
 count=3*len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]};doc={"asset":{"version":"2.0","generator":"Bob semicircular arch"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"luk_polkolisty"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":m["id"],"pbrMetallicRoughness":pbr}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(payload),"byteStride":32,"target":34962}]}
 if surface!="solid":
  image=texture(m);doc["bufferViews"].append({"buffer":0,"byteOffset":len(payload),"byteLength":len(image)});payload.extend(image);doc["images"]=[{"bufferView":1,"mimeType":"image/png"}];doc["textures"]=[{"source":0}];pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0})
 doc["buffers"]=[{"byteLength":len(payload)}];payload.extend(b"\0"*((-len(payload))%4));glb=pack_raw(doc,payload);metric={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metric);need(metric["triangles"]==len(triangles) and all(abs(x-y)<1e-6 for x,y in zip(metric["dims"],(2*R,l+R,d))))
 sagitta=R*(1-math.cos(math.pi/(2*n)));need(sagitta<=.001)
 report={"opening_width_m":w,"straight_height_m":l,"opening_height_m":l+r,"radial_thickness_m":t,"depth_m":d,"segments":n,"sagitta_m":sagitta,"volume_m3":vol,"surface_area_m2":actual_area,"triangles":len(triangles),"dimensions_m":metric["dims"],"material":surface,"preview":"geometry_only","geometric_watertight":True}
 png=raster(triangles,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 blob=out.getvalue();verification("B",blob);return blob,png,report
def answer(r):return f"Utworzyłem łuk półkolisty o świetle {r['opening_width_m']*100:.2f} × {r['opening_height_m']*100:.2f} cm, grubości promieniowej {r['radial_thickness_m']*100:.2f} cm i głębokości {r['depth_m']*100:.2f} cm. Łuk ma {r['segments']} odcinków, odchylenie od idealnego okręgu do {r['sagitta_m']*1000:.2f} mm. Sprawdziłem rzeczywistą zamkniętą powierzchnię, objętość i otwarty prześwit. ZIP zawiera GLB i podgląd geometrii (materiał w GLB). Nie oceniam nośności."
def handle(chat,text,cmd):
 chat.add("user",text)
 try:
  archive,png,r=build(cmd);from parametric_revision069 import anchor
  return chat.result(answer(r),anchor=anchor("arch",archive),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
