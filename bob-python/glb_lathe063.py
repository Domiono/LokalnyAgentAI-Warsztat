"""Generate an original capped solid of revolution from a user's radial profile."""
import base64,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
BAD="Nie utworzyłem bryły obrotowej. Podaj 2–12 par wysokość/promień w cm, od wysokości 0, rosnąco; promień 1–200 cm, wysokość do 400 cm."
LEAD="utworz bryle obrotowa:"
def request(t):
 t=" ".join(fold(t).split()).rstrip(" .!?")
 if not t.startswith(LEAD):return None
 body=t[len(LEAD):].strip()
 if not body.endswith(" cm") or len(body)>300:return ()
 rows=body[:-3].split(";")
 if not 2<=len(rows)<=12:return ()
 out=[]
 for row in rows:
  m=re.fullmatch(r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*/\s*([0-9]{1,3}(?:[.,][0-9]{1,2})?)",row.strip())
  if not m:return ()
  out.append([float(x.replace(",","."))/100 for x in m.groups()])
 return out
def build(profile,wall=None):
 if not 2<=len(profile)<=12 or profile[0][0]!=0 or any(not (0<=h<=4 and .01<=r<=2) for h,r in profile) or any(b[0]-a[0]<.001-1e-10 for a,b in zip(profile,profile[1:])):raise ValueError(BAD)
 original=profile
 H=profile[-1][0]
 if wall is not None:
  if not .005<=wall<=.20 or H-wall<.001 or any(r-wall<.01 for _,r in profile):raise ValueError(BAD)
  for a,b in zip(profile,profile[1:]):
   if a[0]<=wall<=b[0]:
    inner=a[1]+(b[1]-a[1])*(wall-a[0])/(b[0]-a[0])-wall
    break
  inner_profile=[[wall,inner]]+[[h,r-wall] for h,r in profile if h>wall+1e-10]
  if any(b[0]-a[0]<.001-1e-10 for a,b in zip(inner_profile,inner_profile[1:])):raise ValueError(BAD)
  profile=list(profile)+list(reversed(inner_profile))
 sectors=32;rings=[]
 for h,r in profile:
  rings.append([(r*math.cos(2*math.pi*i/sectors),h,r*math.sin(2*math.pi*i/sectors)) for i in range(sectors)])
 triangles=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(a,b,c,uv):
  n=norm(cross(sub(b,a),sub(c,a)))
  if not any(n):raise ValueError(BAD)
  pts=[]
  for p,t in zip((a,b,c),uv):
   f=struct.unpack("<3f",struct.pack("<3f",*p));pts.append(f)
   for i in range(3):low[i]=min(low[i],f[i]);high[i]=max(high[i],f[i])
   buf.extend(struct.pack("<8f",*f,*n,*t))
  triangles.append(pts)
 for k,(bottom,top) in enumerate(zip(rings,rings[1:])):
  v0,v1=(profile[k][0]/H,profile[k+1][0]/H) if wall is None else (k/(len(profile)-1),(k+1)/(len(profile)-1))
  for i in range(sectors):
   j=(i+1)%sectors;u0=i/sectors;u1=(i+1)/sectors
   tri(bottom[i],top[i],top[j],[(u0,v0),(u0,v1),(u1,v1)])
   tri(bottom[i],top[j],bottom[j],[(u0,v0),(u1,v1),(u1,v0)])
 for i in range(sectors):
  j=(i+1)%sectors
  def uv(p,r):return (.5+p[0]/(2*r),.5+p[2]/(2*r))
  r=profile[0][1];tri((0,0,0),rings[0][i],rings[0][j],[(.5,.5),uv(rings[0][i],r),uv(rings[0][j],r)])
  r=profile[-1][1];tri((0,profile[-1][0],0),rings[-1][j],rings[-1][i],[(.5,.5),uv(rings[-1][j],r),uv(rings[-1][i],r)])
 count=len(triangles)*3
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":count,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))]
 acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob radial profile"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"bryla_obrotowa"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.42,.43,.45,1],"roughnessFactor":.65,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=len(triangles) or abs(m["dims"][1]-H)>1e-6 or abs(m["lo"][1])>1e-8:raise ValueError(BAD)
 png=raster(triangles,"iso")
 report={"profile_m":original,"sectors":sectors,"triangles":len(triangles),"dimensions_m":m["dims"],"min_y_m":m["lo"][1],"solid_capped":wall is None}
 if wall is not None:report.update(open_mouth=True,radial_wall_m=wall,bottom_m=wall,inner_profile_m=inner_profile)
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 return b.getvalue(),png,report
def answer(r):
 x,h,z=r["dimensions_m"]
 return f"Utworzyłem bryłę obrotową z własnego profilu: {r['triangles']} trójkątów, średnica {x*100:.1f} cm, wysokość {h*100:.1f} cm. Zamknięta pełna bryła, nie puste naczynie. Rzeczywista geometria GLB z normalnymi i UV; podgląd uproszczony. Pobierz ZIP z modelem i pomiarami."
def handle(chat,profile):
 try:
  archive,png,r=build(profile)
  from profile_revision063 import anchor
  return chat.result(answer(r),anchor=anchor("lathe",profile),photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
