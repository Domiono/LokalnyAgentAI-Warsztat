"""Circular-aperture sheet with seam-matched rectangular cells."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_index_exact065 import pack_raw
from glb_scene060 import inspect
from scene_goal_facts068 import verification
from sketch_glb060 import texture
from sketch_renderer059 import _PERIOD
from model_material067 import COLORS
BAD="Nie utworzyłem płyty perforowanej. Podaj szerokość, głębokość, grubość, liczbę kolumn i rzędów oraz średnicę okrągłych otworów. Otwory muszą mieścić się z zapasem materiału co najmniej 1,5 cm od krawędzi komórki. Maksymalnie 36 otworów; nie oceniam wytrzymałości."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
HEAD=re.compile(r"(?:zbuduj|stworz|utworz|zrob) (?:mi )?(?:(drewniana|metalowa|kamienna|tkaninowa) )?(?:perforowana plyte|plyte perforowana)(?: 3d)?(?:,|:| o)")
P=re.compile(rf"\s*(?:szerokosc|szerokosci) {N} cm,? (?:glebokosc|glebokosci) {N} cm,? (?:grubosc|grubosci) {N} cm,? ([1-8]) (?:kolumn|kolumny|kolumne) i ([1-8]) (?:rzedow|rzedy|rzad) okraglych otworow (?:o )?srednic[ay] {N} cm")
MATS={"drewniana":"wood","metalowa":"metal","kamienna":"stone","tkaninowa":"fabric"}
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?");m=HEAD.match(t)
 if not m:return None
 p=P.fullmatch(t[m.end():])
 if not p:return ()
 a=[float(x.replace(",",".")) for x in p.groups()]
 return a[0]/100,a[1]/100,a[2]/100,int(a[3]),int(a[4]),a[5]/100,MATS.get(m[1],"solid")
def need(b):
 if not b:raise ValueError(BAD)
def samples(hx,hz,r):
 n=max(4,math.ceil(math.pi/(4*math.acos(1-.001/r))));need(n<=32)
 alpha=math.atan2(hz,hx);first=[math.pi/2*i/n for i in range(n+1)]
 near=min(range(len(first)),key=lambda i:abs(first[i]-alpha))
 if abs(first[near]-alpha)>1e-10:first.append(alpha)
 else:first[near]=alpha
 first.sort()
 # Explicit symmetric signs guarantee matching tile seams after float32 conversion.
 out=[]
 for k in range(4):
  seq=first if k%2==0 else list(reversed(first))
  for a in seq[:-1]:
   theta=(a,math.pi-a,math.pi+a,2*math.pi-a)[k]
   x,z=math.cos(a),math.sin(a);sx=1 if k in (0,3) else -1;sz=1 if k<2 else -1
   x=0. if abs(x)<1e-12 else x;z=0. if abs(z)<1e-12 else z
   factor=min(hx/x if x else math.inf,hz/z if z else math.inf)
   ox=min(hx,x*factor);oz=min(hz,z*factor)
   if abs(ox-hx)<1e-12:ox=hx
   if abs(oz-hz)<1e-12:oz=hz
   out.append((sx*x*r,sz*z*r,sx*ox,sz*oz,theta))
 return out
def build(cmd):
 need(bool(cmd));w,d,h,cols,rows,diam,surface=cmd;r=diam/2;dx=w/cols;dz=d/rows;hx=dx/2;hz=dz/2
 need(.10<=w<=4 and .10<=d<=4 and .015<=h<=.5 and 1<=cols<=8 and 1<=rows<=8 and 2<=cols*rows<=36 and r>=.015 and min(hx,hz)-r>=.015)
 sample=samples(hx,hz,r);n=len(sample);need(4<=n<=136 and cols*rows*n*6+2*n*(cols+rows)<=20000)
 xedges=[-w/2+i*dx for i in range(cols+1)];zedges=[-d/2+i*dz for i in range(rows+1)]
 m={"id":"plyta_material","color":COLORS.get(surface,[.42,.43,.45]),"roughness":.4 if surface=="metal" else .72 if surface!="solid" else .65,"metallic":.65 if surface=="metal" else 0.,"texture":surface}
 period=_PERIOD[surface];triangles=[];payload=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(pts):
   ps=[struct.unpack("<3f",struct.pack("<3f",*pt)) for pt in pts];normal=norm(cross(sub(ps[1],ps[0]),sub(ps[2],ps[0])));need(any(normal));axis=max(range(3),key=lambda j:abs(normal[j]));a,b=(axis+1)%3,(axis+2)%3
   for p in ps:
    for k in range(3):low[k]=min(low[k],p[k]);high[k]=max(high[k],p[k])
    payload.extend(struct.pack("<8f",*p,*normal,p[a]/period[0],p[b]/period[1]*(1 if normal[axis]>0 else -1)))
   triangles.append(ps)
 def quad(p):
  tri([p[0],p[1],p[2]]);tri([p[0],p[2],p[3]])
 for iz in range(rows):
  cz=(zedges[iz]+zedges[iz+1])/2
  for ix in range(cols):
   cx=(xedges[ix]+xedges[ix+1])/2;ob=[];ib=[]
   for ix1,iz1,ox,oz,a in sample:
    X=xedges[ix] if ox==-hx else xedges[ix+1] if ox==hx else cx+ox
    Z=zedges[iz] if oz==-hz else zedges[iz+1] if oz==hz else cz+oz
    ob.append((round(X,12),0.,round(Z,12)));ib.append((round(cx+ix1,12),0.,round(cz+iz1,12)))
   ot=[(x,h,z) for x,y,z in ob];it=[(x,h,z) for x,y,z in ib]
   for i in range(n):
    j=(i+1)%n;quad([ob[i],ob[j],ib[j],ib[i]]);quad([ot[i],it[i],it[j],ot[j]]);quad([ib[i],ib[j],it[j],it[i]])
    ox,oz=sample[i][2:4];px,pz=sample[j][2:4]
    border=(ix==0 and ox==px==-hx or ix==cols-1 and ox==px==hx or iz==0 and oz==pz==-hz or iz==rows-1 and oz==pz==hz)
    if border:quad([ob[i],ot[i],ot[j],ob[j]])
 circle_area=sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(sample,sample[1:]+sample[:1]))/2
 expected=(w*d-cols*rows*circle_area)*h
 vol=actual_area=0.;edges=collections.Counter()
 for a,b,c in triangles:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  v=cross(sub(b,a),sub(c,a));actual_area+=math.sqrt(sum(x*x for x in v))/2
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 need(math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-8) and all(v==1 and edges[y,x]==1 for (x,y),v in edges.items()))
 count=3*len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]};doc={"asset":{"version":"2.0","generator":"Bob perforated rectangular slab"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"plyta_perforowana"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":m["id"],"pbrMetallicRoughness":pbr}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(payload),"byteStride":32,"target":34962}]}
 if surface!="solid":
  image=texture(m);doc["bufferViews"].append({"buffer":0,"byteOffset":len(payload),"byteLength":len(image)});payload.extend(image);doc["images"]=[{"bufferView":1,"mimeType":"image/png"}];doc["textures"]=[{"source":0}];pbr.update(baseColorFactor=[1,1,1,1],baseColorTexture={"index":0})
 doc["buffers"]=[{"byteLength":len(payload)}];payload.extend(b"\0"*((-len(payload))%4));glb=pack_raw(doc,payload);metric={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=metric);need(metric["triangles"]==len(triangles) and all(abs(a-b)<1e-6 for a,b in zip(metric["dims"],(w,h,d))))
 gap=max((sample[(i+1)%n][4]-sample[i][4])%(2*math.pi) for i in range(n));sagitta=r*(1-math.cos(gap/2));need(sagitta<=.001)
 report={"width_m":w,"depth_m":d,"thickness_m":h,"columns":cols,"rows":rows,"hole_diameter_m":diam,"pitch_m":[dx,dz],"hole_count":cols*rows,"circle_segments":n,"sagitta_m":sagitta,"volume_m3":vol,"surface_area_m2":actual_area,"triangles":len(triangles),"dimensions_m":metric["dims"],"material":surface,"preview":"geometry_only","geometric_watertight":True,"through_openings":True}

 png=raster(triangles,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 blob=out.getvalue();verification("B",blob);return blob,png,report
def answer(r):return f"Utworzyłem płytę perforowaną {r['width_m']*100:.2f} × {r['depth_m']*100:.2f} cm, grubości {r['thickness_m']*100:.2f} cm, z {r['hole_count']} okrągłymi otworami na wylot o średnicy {r['hole_diameter_m']*100:.2f} cm. Rozmieściłem je równomiernie w {r['columns']} kolumnach i {r['rows']} rzędach. Odchylenie łuku do {r['sagitta_m']*1000:.2f} mm. Sprawdziłem rzeczywistą zamkniętą geometrycznie powierzchnię materiału, bez wewnętrznych ścian między komórkami. ZIP zawiera GLB i podgląd geometrii; nie oceniam wytrzymałości."
def handle(chat,text,cmd):
 chat.add("user",text)
 try:
  archive,png,r=build(cmd);from parametric_revision069 import anchor
  return chat.result(answer(r),anchor=anchor("panel",archive),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,IndexError,struct.error,zipfile.BadZipFile):return chat.result(BAD)
