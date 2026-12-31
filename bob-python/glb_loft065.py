"""Model-free arbitrary solid from ordered rectangular/elliptical cross-sections."""
import base64,collections,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
BAD="Nie utworzyłem bryły z przekrojów. Podaj 2–10 przekrojów od wysokości 0 cm, rosnąco; prostokąt, owal/elipsę lub okrąg; szerokość i głębokość 2–400 cm, opcjonalny środek X/Z, wysokość maks. 400 cm."
LEAD="utworz bryle z przekrojow:"
N=r"[0-9]{1,3}(?:[.,][0-9]{1,2})?"
ROW=re.compile(rf"(?:na\s+)?({N}) cm (prostokat|owal|elipsa|okrag) ({N})\s*[x×]\s*({N}) cm(?: srodek (-?{N})\s*/\s*(-?{N}) cm)?")
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 if len(t)>1000:return ()
 rows=t[len(LEAD):].strip().split(";");out=[]
 for row in rows:
  m=ROW.fullmatch(row.strip())
  if not m:return ()
  h,kind,w,d,x,z=m.groups()
  out.append([kind,*[float(v.replace(",",".")) if v is not None else 0. for v in (h,w,d,x,z)]])
 return out
S=16
def ring(kind,h,w,d,x,z):
 # Four corner samples are guaranteed on rectangles; cardinal samples on ellipses.
 # The corresponding ring vertices keep the same winding and approximately same radial order.
 result=[]
 for i in range(S):
  if kind=="prostokat":
   segment=i//4;t=(i%4)/4
   q=[(w/2,-d/2+d*t),(w/2-w*t,d/2),(-w/2,d/2-d*t),(-w/2+w*t,-d/2)][segment]
  else:
   a=-math.pi/4+2*math.pi*i/S;q=(w/2*math.cos(a),d/2*math.sin(a))
  result.append(((x+q[0])/100,h/100,(z+q[1])/100))
 return result
def validate(profile):
 if not 2<=len(profile)<=10 or profile[0][1]!=0:raise ValueError(BAD)
 for k,(kind,h,w,d,x,z) in enumerate(profile):
  if kind not in ("prostokat","owal","elipsa","okrag") or not all(math.isfinite(v) for v in (h,w,d,x,z)) or not 0<=h<=400 or not 2<=w<=400 or not 2<=d<=400 or abs(x)+w/2>400 or abs(z)+d/2>400 or (kind=="okrag" and abs(w-d)>1e-8):raise ValueError(BAD)
  if k and h-profile[k-1][1]<1-1e-8:raise ValueError(BAD)
def build(profile):
 validate(profile);rings=[ring(*p) for p in profile];H=profile[-1][1]/100
 tris=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(a,b,c,uv):
  n=norm(cross(sub(b,a),sub(c,a)))
  if not any(n):raise ValueError(BAD)
  points=[]
  for p,t in zip((a,b,c),uv):
   f=struct.unpack("<3f",struct.pack("<3f",*p));points.append(f)
   for i in range(3):low[i]=min(low[i],f[i]);high[i]=max(high[i],f[i])
   buf.extend(struct.pack("<8f",*f,*n,*t))
  tris.append(points)
 for k,(a,b) in enumerate(zip(rings,rings[1:])):
  y0,y1=profile[k][1]/(H*100),profile[k+1][1]/(H*100)
  for i in range(S):
   j=(i+1)%S;u0=i/S;u1=(i+1)/S
   tri(a[i],b[i],b[j],[(u0,y0),(u0,y1),(u1,y1)])
   tri(a[i],b[j],a[j],[(u0,y0),(u1,y1),(u1,y0)])
 for idx,reverse in ((0,False),(len(rings)-1,True)):
  kind,h,w,d,x,z=profile[idx];r=rings[idx];centre=(x/100,h/100,z/100)
  def uv(p):return (.5+(p[0]-centre[0])*100/w,.5+(p[2]-centre[2])*100/d)
  for i in range(S):
   j=(i+1)%S;a,b=(j,i) if reverse else (i,j)
   tri(centre,r[a],r[b],[(.5,.5),uv(r[a]),uv(r[b])])
 # Validate actual f32 geometry: each edge appears exactly twice in opposite directions.
 edges=collections.Counter();signed_volume=0.
 for a,b,c in tris:
  signed_volume+=(a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6
  for x,y in ((a,b),(b,c),(c,a)):edges[(x,y)]+=1
 if signed_volume<=1e-12 or any(count!=1 or edges[(b,a)]!=1 for (a,b),count in edges.items()):raise ValueError(BAD)
 count=len(tris)*3
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob general cross-section loft"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"bryla_z_przekrojow"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"loft","pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=2*S*len(profile) or abs(m["dims"][1]-H)>1e-6 or abs(m["lo"][1])>1e-8:raise ValueError(BAD)
 png=raster(tris,"iso");report={"cross_sections_cm":profile,"sectors":S,"triangles":len(tris),"dimensions_m":m["dims"],"signed_volume_m3":signed_volume,"edge_pairs":len(edges)//2,"closed_geometric_edge_manifold":True,"notes":"Capped 16-sample planar cross-sections, linear connecting triangles, flat normals, UVs. No strength/FEM guarantee."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 return b.getvalue(),png,report
def answer(r):
 x,h,z=r["dimensions_m"]
 return f"Utworzyłem własną bryłę z {len(r['cross_sections_cm'])} przekrojów: {x*100:.1f} × {z*100:.1f} × {h*100:.1f} cm (szer. × gł. × wys.), {r['triangles']} trójkątów. Zamknięte końce i sprawdzone pary krawędzi rzeczywistej geometrii. Uproszczone płaskie normalne, UV i materiał loft. Nie sprawdzałem wytrzymałości. Pobierz ZIP z GLB."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);return chat.result(answer(r),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
