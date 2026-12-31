"""One local, grounded axial hollow solid with independent radial profiles."""
import base64,collections,hashlib,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
from glb_index_exact065 import pack_raw
from absolute_model064 import linear
from radial_goal068 import S,N,cm,radius
BAD="Nie utworzyłem jednej bryły z otworem na wylot. Podaj wysokość i średnicę zewnętrzną oraz wewnętrzną. Dla zmiennego profilu podaj na każdej kolejnej wysokości obie średnice lub oba promienie, od 0 cm. Otwór musi być otwarty na obu końcach, a ścianka mieć co najmniej 2 mm. Nie zgaduję brakujących danych."
HEAD=re.compile(r"^(?:(?:prosze|teraz)[, ]+)*(?:zrob|stworz|zbuduj|wymodeluj|chce|chcialbym|chcialabym|potrzebuje) (?:mi )?(?:(?:model(?:u)? 3d|model(?:u)?) )?(rure|rury|tuleje|tulei|bryle obrotowa(?: 3d)? z otworem na wylot|bryly obrotowej(?: 3d)? z otworem na wylot)(?: 3d)?(?= |[.,:;]|$)")
DIM=re.compile(r"(wysokosc|wysokosci|dlugosc|dlugosci|srednica|srednicy|promien|promieniu|promienia)(?: (zewnetrzna|zewnetrznej|zewnetrzny|zewnetrznym|zewnetrznego|wewnetrzna|wewnetrznej|wewnetrzny|wewnetrznym|wewnetrznego))? "+N+r" cm")
ROW=re.compile(r"(?:na wysokosci|wysokosc) "+N+r" cm(?:,? (?:ma|jest))?[, ]+?(srednica|promien) zewnetrzn(?:a|y) "+N+r" cm(?:,? i | oraz |, )(?:srednica |promien )?wewnetrzn(?:a|y) "+N+r" cm")
def request(text):
 if not isinstance(text,str) or len(text)>1200:return None
 t=" ".join(fold(text).split()).rstrip(" .!?");h=HEAD.match(t)
 if not h:return None
 from glb_tube064 import request as old
 if old(text) is not None:return None
 body=t[h.end():].strip(" .,:;");color="9ca0a6"
 # optional explicit color; no invented material/texture
 m=re.search(r"(?:[,;.]?\s+)(?:w kolorze|kolorze|kolor) #?([a-f0-9]{6})$",body)
 if m:color=m[1];body=body[:m.start()].rstrip(" ,.;")
 if "bryl" in h[1]:
  p=[]
  for row in re.split(r"[.;](?=\s|$)\s*",body):
   m=ROW.fullmatch(row)
   if not m:return ()
   # Reject mixed radius/diameter labels in one clause. Same unit applies to pair.
   if re.search(r"promien wewn",row) and m[2]!="promien" or re.search(r"srednica wewn",row) and m[2]!="srednica":return ()
   p.append((cm(m[1]),radius(m[2],m[3]),radius(m[2],m[4])))
 else:
  body=re.sub(r"^(?:o |ma )","",body);values={};last_kind=None
  while body:
   m=DIM.match(body)
   if not m:
    # ordinary elision of repeated dimension name: "... średnicy zewnętrznej X i wewnętrznej Y"
    m=re.match(r"(wewnetrzn(?:a|ej|y|ym|ego)|zewnetrzn(?:a|ej|y|ym|ego)) "+N+r" cm",body)
    if not m or last_kind is None:return ()
    key="inner" if m[1].startswith("wewn") else "outer";val=radius(last_kind,m[2])
   else:
    k,qual,v=m.groups()
    if k.startswith(("wysok","dlug")):
     if qual:return ()
     key="h";val=cm(v)
    else:
     if not qual:return ()
     key="inner" if qual.startswith("wewn") else "outer";val=radius(k,v);last_kind=k
   if key in values:return ()
   values[key]=val;body=body[m.end():]
   if not body:break
   sep=re.match(r"(?:,\s*(?:i )?| i | oraz |;\s*|\.\s+)",body)
   if not sep:return ()
   body=body[sep.end():]
  if set(values)!={"h","inner","outer"}:return ()
  p=[(0,values["outer"],values["inner"]),(values["h"],values["outer"],values["inner"])]
 return p,color
def geometry(profile):
 if not 2<=len(profile)<=12 or profile[0][0]!=0 or any(not 0<=h<=4 or not .005<=ri<ro<=2 or ro-ri<.002-1e-10 for h,ro,ri in profile) or any(b[0]-a[0]<.001-1e-10 for a,b in zip(profile,profile[1:])):raise ValueError(BAD)
 H=profile[-1][0];R=max(ro for _,ro,_ in profile);buf=bytearray();tris=[]
 rings=[[[ (r*math.cos(2*math.pi*j/S),h,r*math.sin(2*math.pi*j/S)) for j in range(S)] for r in (ro,ri)] for h,ro,ri in profile]
 def tri(a,b,c,uv):
  pts=[struct.unpack("<3f",struct.pack("<3f",*p)) for p in (a,b,c)]
  n=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
  if not any(n) or len(set(pts))!=3:raise ValueError(BAD)
  for p,t in zip(pts,uv):buf.extend(struct.pack("<8f",*p,*n,*t))
  tris.append(pts)
 def quad(a,b,c,d,rev,u0,u1,v0,v1):
  p=(a,b,c,d);uv=((u0,v0),(u0,v1),(u1,v1),(u1,v0))
  for f in ((0,1,2),(0,2,3)):
   if rev:f=f[::-1]
   tri(*(p[i] for i in f),[uv[i] for i in f])
 for k,(a,b) in enumerate(zip(rings,rings[1:])):
  v,w=profile[k][0]/H,profile[k+1][0]/H
  for j in range(S):
   n=(j+1)%S
   for z in (0,1):quad(a[z][j],b[z][j],b[z][n],a[z][n],z==1,j/S,(j+1)/S,v,w)
 for i in (0,len(profile)-1):
  a=rings[i]
  for j in range(S):
   n=(j+1)%S;quad(a[0][j],a[0][n],a[1][n],a[1][j],i!=0,0,1,0,1)
 # Verify geometric oriented edges and one circular link at each vertex.
 edges=collections.Counter();links=collections.defaultdict(list);vol=0
 for a,b,c in tris:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  for x,y,z in ((a,b,c),(b,c,a),(c,a,b)):edges[x,y]+=1;links[x].append((y,z))
 def frustum(a,b,k):return a[k]**2+a[k]*b[k]+b[k]**2
 expected=S*math.sin(2*math.pi/S)/6*sum((b[0]-a[0])*(frustum(a,b,1)-frustum(a,b,2)) for a,b in zip(profile,profile[1:]))
 if expected<=0 or not math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-9) or any(v!=1 or edges[y,x]!=1 for (x,y),v in edges.items()) or len(links)-len(edges)//2+len(tris)!=0:raise ValueError(BAD)
 for fan in links.values():
  graph=collections.defaultdict(set)
  for a,b in fan:graph[a].add(b);graph[b].add(a)
  if any(len(v)!=2 for v in graph.values()):raise ValueError(BAD)
  seen={next(iter(graph))};todo=list(seen)
  while todo:
   for v in graph[todo.pop()]-seen:seen.add(v);todo.append(v)
  if seen!=set(graph):raise ValueError(BAD)
 return buf,tris,vol,R,H
def build(cmd):
 if len(cmd)!=2:raise ValueError(BAD)
 p,color=cmd;buf,tris,vol,R,H=geometry(p);n=len(tris)
 low=[min(v[i] for t in tris for v in t) for i in range(3)];high=[max(v[i] for t in tris for v in t) for i in range(3)]
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":n*3,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 rgb=[linear(color[i:i+2]) for i in (0,2,4)]+[1]
 doc={"asset":{"version":"2.0","generator":"Bob independent axial bore"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"bryla_z_otworem"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"rgb_"+color,"pbrMetallicRoughness":{"baseColorFactor":rgb,"roughnessFactor":.65,"metallicFactor":0}}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"buffers":[{"byteLength":len(buf)}]}
 glb=pack_raw(doc,buf);m={};inspect(lambda i,k:glb[i:i+k],len(glb),metrics=m)
 if m["triangles"]!=n or any(abs(a-b)>1e-6 for a,b in zip(m["dims"],(2*R,H,2*R))):raise ValueError(BAD)
 report={"profile_m":p,"dimensions_m":m["dims"],"triangles":n,"sectors":S,"volume_m3":vol,"edge_manifold":True,"vertex_manifold":True,"genus":1,"open_ends":True,"min_bore_diameter_m":2*min(ri for _,_,ri in p),"min_radial_wall_m":min(ro-ri for _,ro,ri in p),"color_srgb":color,"model_invoked":False,"glb_sha256":hashlib.sha256(glb).hexdigest()}
 png=raster(tris,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 return out.getvalue(),png,report
def answer(r):return f"Utworzyłem jedną bryłę obrotową z otworem na wylot: {r['triangles']} trójkątów, najmniejsza średnica otworu {r['min_bore_diameter_m']*100:.2f} cm, najmniejsza grubość promieniowa ścianki {r['min_radial_wall_m']*100:.2f} cm. Sprawdziłem objętość i zamkniętą geometrycznie powierzchnię materiału, oba końce otwarte. Rzeczywisty GLB i podgląd w ZIP; bez obliczeń wytrzymałości lub szczelności fizycznej."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);return chat.result(answer(r),anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
