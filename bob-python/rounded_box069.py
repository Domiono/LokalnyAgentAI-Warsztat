"""Rounded rectangular open-top enclosure with independent wall and floor."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_index_exact065 import pack_raw
from glb_scene060 import inspect
from scene_goal_facts068 import verification
from sketch_glb060 import texture
from sketch_renderer059 import _PERIOD
from model_material067 import COLORS
BAD="Nie utworzyłem otwartej bryły z zaokrąglonymi narożnikami. Podaj zewnętrzną szerokość, głębokość i wysokość, promień narożników, grubość ścian i dna. Wymiary do 4 m, promień musi pozostawić proste krawędzie oraz miejsce na ściany. Nie oceniam szczelności użytkowej ani nośności."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
HEAD=re.compile(r"(?:zbuduj|stworz|utworz|zrob) (?:mi )?(?:(drewniany|metalowy|kamienny|tkaninowy) )?(?:otwarty )?pojemnik z zaokraglonymi naroznikami(?: 3d)?(?:,|:| o)")
P=re.compile(rf"\s*(?:szerokosc|szerokosci) zewnetrzn(?:a|ej) {N} cm,? (?:glebokosc|glebokosci) {N} cm,? (?:wysokosc|wysokosci) {N} cm,? (?:promien|promieniu) naroznikow {N} cm,? (?:grubosc|grubosci) scian {N} cm,? (?:i )?(?:grubosc|grubosci) dna {N} cm")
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
 need(bool(cmd));w,d,H,r,t,f,surface=cmd
 need(.10<=w<=4 and .10<=d<=4 and .015<=f and f+.015<=H<=4 and .015<=t and r-t>=.005 and min(w,d)/2-r>=.005)
 n=max(4,math.ceil(math.pi/(4*math.acos(1-.001/r))));need(n<=32)
 def ring(y,ww,dd,rr):
  result=[]
  for k,(cx,cz) in enumerate(((ww/2-rr,dd/2-rr),(-ww/2+rr,dd/2-rr),(-ww/2+rr,-dd/2+rr),(ww/2-rr,-dd/2+rr))):
   for j in range(n+1):
    a=math.pi/2*(k+j/n);result.append((cx+rr*math.cos(a),y,cz+rr*math.sin(a)))
  return result
 ob=ring(0,w,d,r);ot=ring(H,w,d,r);ib=ring(f,w-2*t,d-2*t,r-t);it=ring(H,w-2*t,d-2*t,r-t)
 m={"id":"pojemnik_material","color":COLORS.get(surface,[.42,.43,.45]),"roughness":.4 if surface=="metal" else .72 if surface!="solid" else .65,"metallic":.65 if surface=="metal" else 0.,"texture":surface}
 period=_PERIOD[surface];triangles=[];payload=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(pts):
   ps=[struct.unpack("<3f",struct.pack("<3f",*pt)) for pt in pts];normal=norm(cross(sub(ps[1],ps[0]),sub(ps[2],ps[0])));need(any(normal));axis=max(range(3),key=lambda j:abs(normal[j]));a,b=(axis+1)%3,(axis+2)%3
   for p in ps:
    for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
    payload.extend(struct.pack("<8f",*p,*normal,p[a]/period[0],p[b]/period[1]*(1 if normal[axis]>0 else -1)))
   triangles.append(ps)
 def quad(p):
  tri([p[0],p[1],p[2]]);tri([p[0],p[2],p[3]])
 for i in range(len(ob)):
  j=(i+1)%len(ob);quad([ob[i],ot[i],ot[j],ob[j]]);quad([ib[i],ib[j],it[j],it[i]]);quad([ot[i],it[i],it[j],ot[j]])
  tri([(0,0,0),ob[i],ob[j]]);tri([(0,f,0),ib[j],ib[i]])
 def area(ww,dd,rr):return ww*dd-(4-2*n*math.sin(math.pi/(2*n)))*rr*rr
 expected=area(w,d,r)*H-area(w-2*t,d-2*t,r-t)*(H-f)
 vol=actual_area=0.;edges=collections.Counter()
 for a,b,c in triangles:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  v=cross(sub(b,a),sub(c,a));actual_area+=math.sqrt(sum(x*x for x in v))/2
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 need(math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-8) and all(v==1 and edges[y,x]==1 for (x,y),v in edges.items()))
 count=3*len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]};doc={"asset":{"version":"2.0","generator":"Bob rounded rectangular enclosure"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"pojemnik_zaokraglony"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":m["id"],"pbrMetallicRoughness":pbr}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(payload),"byteStride":32,"target":34962}]}
 if surface!="solid":
  image=texture(m);doc["bufferViews"].append({"buffer":0,"byteOffset":len(payload),"byteLength":len(image)});payload.extend(image);doc["images"]=[{"bufferView":1,"mimeType":"image/png"}];doc["textures"]=[{"source":0}];pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0})
 doc["buffers"]=[{"byteLength":len(payload)}];payload.extend(b"\0"*((-len(payload))%4));glb=pack_raw(doc,payload);metric={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metric);need(metric["triangles"]==len(triangles) and all(abs(a-b)<1e-6 for a,b in zip(metric["dims"],(w,H,d))))
 sagitta=r*(1-math.cos(math.pi/(4*n)));need(sagitta<=.001)
 report={"outer_width_m":w,"outer_depth_m":d,"height_m":H,"corner_radius_m":r,"wall_m":t,"floor_m":f,"quarter_segments":n,"sagitta_m":sagitta,"volume_m3":vol,"surface_area_m2":actual_area,"triangles":len(triangles),"dimensions_m":metric["dims"],"material":surface,"preview":"geometry_only","geometric_watertight":True,"open_top":True}

 png=raster(triangles,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 blob=out.getvalue();verification("B",blob);return blob,png,report
def answer(r):return f"Utworzyłem otwarty pojemnik z zaokrąglonymi narożnikami o wymiarach {r['outer_width_m']*100:.2f} × {r['outer_depth_m']*100:.2f} × {r['height_m']*100:.2f} cm, promieniu {r['corner_radius_m']*100:.2f} cm, ścianach {r['wall_m']*100:.2f} cm i dnie {r['floor_m']*100:.2f} cm. Odchylenie łuku do {r['sagitta_m']*1000:.2f} mm. Sprawdziłem rzeczywistą zamkniętą geometrycznie powierzchnię i objętość materiału. ZIP zawiera GLB i podgląd geometrii. Nie oceniam szczelności użytkowej ani nośności."
def handle(chat,text,cmd):
 chat.add("user",text)
 try:
  archive,png,r=build(cmd);from parametric_revision069 import anchor
  return chat.result(answer(r),anchor=anchor("box",archive),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
