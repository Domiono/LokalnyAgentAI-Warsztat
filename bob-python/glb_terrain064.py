"""Model-free terrain from a user-declared opaque grayscale PNG heightmap."""
import base64,hashlib,io,json,math,re,struct,zipfile
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
from png_alpha056 import decode
from program_adapters import safe_path
BAD="Nie utworzyłem terenu. Wymagam nieprzezroczystej szarej mapy wysokości PNG 8-bit i wymiarów 0,1–200 m, wysokość do 50 m."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
def request(t):
 m=re.fullmatch(r"(?iu)(?:zbuduj|utwórz|utworz|zrób|zrob) teren z mapy wysoko[śs]ci ([A-Za-z0-9_./-]{1,160}\.png) szeroko[śs][ćc] "+N+r" m g[lł][ęe]boko[śs][ćc] "+N+r" m wysoko[śs][ćc] "+N+r" m[?!]?",t.strip())
 return (m[1],*(float(x.replace(",",".")) for x in m.groups()[1:])) if m else None
def build(raw,W,D,H):
 if not (.1<=W<=200 and .1<=D<=200 and .1<=H<=50):raise ValueError(BAD)
 w,h,ch,pix,_,counts=decode(raw)
 if w<2 or h<2 or counts[2]!=w*h:raise ValueError(BAD)
 for i in range(w*h):
  j=i*ch
  if ch>=3 and (pix[j]!=pix[j+1] or pix[j]!=pix[j+2]):raise ValueError(BAD)
 gw,gh=min(w,32),min(h,32)
 grid=[]
 for y in range(gh):
  sy=(2*y*(h-1)+gh-1)//(2*(gh-1));row=[]
  for x in range(gw):
   sx=(2*x*(w-1)+gw-1)//(2*(gw-1));v=pix[(sy*w+sx)*ch]
   row.append((W*(x/(gw-1)-.5),H*v/255,D*(y/(gh-1)-.5)))
  grid.append(row)
 triangles=[];buf=bytearray();low=[math.inf]*3;high=[-math.inf]*3
 def tri(coords):
  p=[grid[y][x] for x,y in coords];n=norm(cross(sub(p[1],p[0]),sub(p[2],p[0])))
  if n[1]<=0:raise ValueError(BAD)
  actual=[]
  for (x,y),v in zip(coords,p):
   f=struct.unpack("<3f",struct.pack("<3f",*v));actual.append(f)
   for i in range(3):low[i]=min(low[i],f[i]);high[i]=max(high[i],f[i])
   buf.extend(struct.pack("<8f",*f,*n,x/(gw-1),y/(gh-1)))
  triangles.append(actual)
 for y in range(gh-1):
  for x in range(gw-1):
   tri(((x,y),(x,y+1),(x+1,y+1)));tri(((x,y),(x+1,y+1),(x+1,y)))
 N=len(triangles);acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":N*3,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 doc={"asset":{"version":"2.0","generator":"Bob heightmap terrain"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"teren"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"pbrMetallicRoughness":{"baseColorFactor":[.25,.34,.19,1],"roughnessFactor":.9,"metallicFactor":0}}],"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"accessors":acc,"buffers":[{"byteLength":len(buf)}]}
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(buf),len(js),b"JSON")+js+struct.pack("<I4s",len(buf),b"BIN\0")+buf
 m={};inspect(lambda i,n:glb[i:i+n],len(glb),metrics=m)
 if m["triangles"]!=2*(gw-1)*(gh-1) or abs(m["dims"][0]-W)>1e-5 or abs(m["dims"][2]-D)>1e-5:raise ValueError(BAD)
 png=raster(triangles,"iso");report={"grid":[gw,gh],"source_pixels":[w,h],"source_sha256":hashlib.sha256(raw).hexdigest(),"dimensions_m":m["dims"],"height_scale_m":H,"height_min_m":m["lo"][1],"height_max_m":m["hi"][1],"triangles":N,"open_surface":True,"sampling":"nearest, linear grayscale 0..255, row 0 at negative Z"}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report,allow_nan=False))
 return b.getvalue(),png,report
def answer(r):return f"Utworzyłem teren 3D z mapy wysokości: siatka {r['grid'][0]} × {r['grid'][1]}, {r['triangles']} trójkątów, wysokość od {r['height_min_m']:.2f} do {r['height_max_m']:.2f} m. Rzeczywista siatka GLB, UV i podgląd w ZIP. To powierzchnia low-poly; bez automatycznych kolizji, roślin i tekstury. Oryginał PNG bez zmian."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".png"})
  with path.open("rb") as f:raw=f.read(8*1024*1024+1)
  archive,png,r=build(raw,*cmd[1:])
  return chat.result(answer(r),anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
