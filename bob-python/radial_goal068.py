"""Grounded local solid-of-revolution goal: actual geometry, not object templates."""
import base64,collections,hashlib,io,json,math,re,struct,zipfile
from natural_chat import fold
from glb_preview060 import raster,cross,sub,norm
from glb_scene060 import inspect
from glb_index_exact065 import pack_raw
from absolute_model064 import linear
BAD="Nie utworzyłem bryły obrotowej. Potrzebuję jednej bryły, dokładnej wysokości oraz średnicy lub promienia. Dla własnego profilu podaj kolejne wysokości i średnice lub promienie, od 0 cm; promień 0 jest możliwy tylko na końcu profilu. Nie zgaduję dodatkowych wymiarów ani materiałów."
N=r"([0-9]{1,3}(?:[.,][0-9]{1,2})?)"
HEAD=re.compile(r"^(?:(?:prosze|teraz)[, ]+)*(?:zrob|stworz|zbuduj|wymodeluj|chce|chcialbym|chcialabym|potrzebuje) (?:mi )?(?:(?:model(?:u)? 3d|model(?:u)?) )?(walec|walca|stozek sciety|stozka scietego|stozek|stozka|bryle obrotowa|bryly obrotowej)(?: 3d)?(?= |[.,:;]|$)")
DIM=re.compile(r"(wysokosc|wysokosci|srednica|srednicy|promien|promieniu|promienia)(?: (podstawy|dna|gory|gornej podstawy|dolnej podstawy|na dole|na gorze))? "+N+r" cm")
ROW=re.compile(r"(?:na wysokosci|wysokosc) "+N+r" cm(?:,? (?:ma|jest))?[, ]+?(srednica|srednicy|promien|promieniu) "+N+r" cm")
MAT=re.compile(r"(?:kolor(?:ze)?|w kolorze) #?([a-f0-9]{6})")
S=64
def cm(v):return float(v.replace(',','.'))/100
def radius(k,v):return cm(v)/(2 if k.startswith("srednic") else 1)
def request(text):
 if not isinstance(text,str) or len(text)>1200:return None
 t=" ".join(fold(text).split()).rstrip(" .!?");h=HEAD.match(t)
 if not h:return None
 body=t[h.end():].strip(" .,:;");kind=h[1];mats=re.findall(r"(?:kolor(?:ze)?|w kolorze) #?([a-f0-9]{6})(?![a-z0-9])",body)
 if len(mats)>1:return ()
 m=re.search(r"(?:[,;.]?\s+)(?:w kolorze|kolorze|kolor) #?([a-f0-9]{6})$",body)
 color=m[1] if m else "9ca0a6";body=body[:m.start()].rstrip(" ,.;") if m else body
 if "bryl" in kind:
  rows=re.split(r"[.;](?=\s|$)\s*",body);p=[]
  for row in rows:
   r=ROW.fullmatch(row)
   if not r:return ()
   p.append((cm(r[1]),radius(r[2],r[3])))
 else:
  body=re.sub(r"^(?:o |ma )","",body);pvals={}
  # Strictly consume dimension clauses; no unrepresented modifiers accepted.
  while body:
   m=DIM.match(body)
   if not m:return ()
   key="h" if m[1].startswith("wysok") else ("top" if m[2] in ("gory","gornej podstawy","na gorze") else "bottom" if m[2] else "r")
   if key in pvals or key=="h" and m[2]:return ()
   pvals[key]=cm(m[3]) if key=="h" else radius(m[1],m[3]);body=body[m.end():]
   if not body:break
   sep=re.match(r"(?:,\s*(?:i )?| i | oraz |;\s*|\.\s+)",body)
   if not sep:return ()
   body=body[sep.end():]
  if kind.startswith("wal"):
   if set(pvals) not in ({"h","r"},{"h","bottom"}):return ()
   r=pvals.get("r",pvals.get("bottom"));p=[(0,r),(pvals["h"],r)]
  elif "sciet" in kind:
   if set(pvals)!={"h","bottom","top"} or min(pvals["top"],pvals["bottom"])<=0:return ()
   p=[(0,pvals["bottom"]),(pvals["h"],pvals["top"])]
  else:
   if set(pvals) not in ({"h","r"},{"h","bottom"}):return ()
   p=[(0,pvals.get("r",pvals.get("bottom"))),(pvals["h"],0)]
 return p,color
def geometry(profile,color):
 if not 2<=len(profile)<=12 or profile[0][0]!=0 or any(not 0<=h<=4 or not (r==0 or .01<=r<=2) or (r==0 and i not in (0,len(profile)-1)) for i,(h,r) in enumerate(profile)) or any(b[0]-a[0]<.001-1e-10 or a[1]==b[1]==0 for a,b in zip(profile,profile[1:])):raise ValueError(BAD)
 H=profile[-1][0];R=max(r for _,r in profile);buf=bytearray();tris=[]
 rings=[[(0.,h,0.) if r==0 else (r*math.cos(2*math.pi*j/S),h,r*math.sin(2*math.pi*j/S)) for j in range(S)] for h,r in profile]
 def tri(a,b,c,uv):
  pts=[struct.unpack("<3f",struct.pack("<3f",*p)) for p in (a,b,c)]
  n=norm(cross(sub(pts[1],pts[0]),sub(pts[2],pts[0])))
  if not any(n) or len(set(pts))!=3:raise ValueError(BAD)
  for p,t in zip(pts,uv):buf.extend(struct.pack("<8f",*p,*n,*t))
  tris.append(pts)
 for i,(a,b) in enumerate(zip(rings,rings[1:])):
  v,w=profile[i][0]/H,profile[i+1][0]/H
  for j in range(S):
   k=(j+1)%S;u,z=j/S,(j+1)/S
   if profile[i+1][1]>0:tri(a[j],b[j],b[k],[(u,v),(u,w),(z,w)])
   if profile[i][1]>0:tri(a[j],b[k],a[k],[(u,v),(z,w),(z,v)])
 for i in (0,len(profile)-1):
  h,r=profile[i]
  if r==0:continue
  for j in range(S):
   k=(j+1)%S;a,b=(j,k) if i==0 else (k,j)
   uv=lambda p:(.5+p[0]/(2*r),.5+p[2]/(2*r))
   tri((0,h,0),rings[i][a],rings[i][b],[(.5,.5),uv(rings[i][a]),uv(rings[i][b])])
 edges=collections.Counter();vol=0
 for a,b,c in tris:
  vol+=sum(x*y for x,y in zip(a,cross(b,c)))/6
  for x,y in ((a,b),(b,c),(c,a)):edges[x,y]+=1
 expected=S*math.sin(2*math.pi/S)/6*sum((b[0]-a[0])*(a[1]**2+a[1]*b[1]+b[1]**2) for a,b in zip(profile,profile[1:]))
 if expected<=0 or not math.isclose(vol,expected,rel_tol=1e-6,abs_tol=1e-9) or any(v!=1 or edges[y,x]!=1 for (x,y),v in edges.items()):raise ValueError(BAD)
 return buf,tris,vol,R,H
def build(cmd):
 if len(cmd)!=2:raise ValueError(BAD)
 profile,color=cmd;buf,tris,vol,R,H=geometry(profile,color);n=len(tris)
 low=[min(p[i] for t in tris for p in t) for i in range(3)];high=[max(p[i] for t in tris for p in t) for i in range(3)]
 acc=[{"bufferView":0,"byteOffset":off,"componentType":5126,"count":n*3,"type":kind} for off,kind in ((0,"VEC3"),(12,"VEC3"),(24,"VEC2"))];acc[0].update(min=low,max=high)
 rgb=[linear(color[i:i+2]) for i in (0,2,4)]+[1]
 doc={"asset":{"version":"2.0","generator":"Bob grounded radial goal"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"bryla_obrotowa"}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1,"TEXCOORD_0":2},"material":0,"mode":4}]}],"materials":[{"name":"rgb_"+color,"pbrMetallicRoughness":{"baseColorFactor":rgb,"roughnessFactor":.65,"metallicFactor":0}}],"accessors":acc,"bufferViews":[{"buffer":0,"byteOffset":0,"byteLength":len(buf),"byteStride":32,"target":34962}],"buffers":[{"byteLength":len(buf)}]}
 glb=pack_raw(doc,buf);m={};inspect(lambda i,k:glb[i:i+k],len(glb),metrics=m)
 if m["triangles"]!=n or any(abs(a-b)>1e-6 for a,b in zip(m["dims"],(2*R,H,2*R))):raise ValueError(BAD)
 report={"profile_m":profile,"dimensions_m":m["dims"],"triangles":n,"sectors":S,"volume_m3":vol,"edge_manifold":True,"solid_capped":True,"color_srgb":color,"model_invoked":False,"glb_sha256":hashlib.sha256(glb).hexdigest()}
 png=raster(tris,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("model.glb",glb);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(report))
 return out.getvalue(),png,report
def answer(r):return f"Utworzyłem pełną bryłę obrotową lokalnie: średnica maks. {r['dimensions_m'][0]*100:.1f} cm, wysokość {r['dimensions_m'][1]*100:.1f} cm, {r['triangles']} trójkątów. Sprawdziłem wymiary, objętość i zamknięte krawędzie. Kolor #{r['color_srgb']}, prosty materiał PBR, podgląd geometrii oraz rzeczywisty GLB w ZIP."
def handle(chat,cmd):
 try:
  archive,png,r=build(cmd);return chat.result(answer(r),anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (ValueError,TypeError,KeyError,OSError,OverflowError,struct.error):return chat.result(BAD)
