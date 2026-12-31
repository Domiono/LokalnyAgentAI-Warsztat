"""Fit a complete static GLB to three explicit independent world dimensions."""
import base64,hashlib,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_relative_place066 import bounds,ranges,local_delta
from glb_index_exact065 import unique
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie dopasowałem wymiarów modelu GLB. Wskaż statyczny kompletny model, trzy wymiary X/Y/Z od 1 do 10000 cm i wyraźnie zezwól na zmianę proporcji. Nie zmieniam animacji, rigów ani osobliwych transformacji. Limit 6 MiB, 20 tys. trójkątów i skala każdego wymiaru od 0,001 do 1000. Oryginał zachowany."
N=r"([0-9]{1,5}(?:[.,][0-9]{1,2})?)"
PREFIX=r"(?iu)(?:dopasuj|przeskaluj|ustaw)\s+(?:cały |caly )?model\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+do\s+(?:wymiarów|wymiarow)\s+"
SUFFIX=r"(?:,?\s*bez\s+zachowania\s+proporcji)(,?\s+(?:i\s+)?(?:postaw|ustaw)\s+na\s+(?:podłożu|podlozu|ziemi))?[?!]?"
RE=re.compile(PREFIX+N+r"\s*(?:x|×)\s*"+N+r"\s*(?:x|×)\s*"+N+r"\s*cm\s*\(X/Y/Z\)"+SUFFIX)
NAMED=re.compile(PREFIX+r"(?:szerokość|szerokosc)\s+"+N+r"\s*cm,?\s+(?:wysokość|wysokosc)\s+"+N+r"\s*cm,?\s+(?:głębokość|glebokosc)\s+"+N+r"\s*cm"+SUFFIX)
HEAD=re.compile(PREFIX+r"(?:[0-9]|szerokość|szerokosc)")
def request(text):
 m=RE.fullmatch(text.strip()) or NAMED.fullmatch(text.strip())
 if m:return (m[1],tuple(float(m[k].replace(",","."))/100 for k in (2,3,4)),bool(m[5]))
 return () if HEAD.match(text.strip()) else None
def need(b):
 if not b:raise ValueError(BAD)
def sha(x):return hashlib.sha256(x).hexdigest()
def build(raw,targets,ground):
 need(len(targets)==3 and all(.01<=x<=100 for x in targets))
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 before=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=before);records,total=ranges(doc);need(total==len(before) and len(records)==len(doc["nodes"]) and 0<len(before)<=20000 and len(records)<1000)
 for rec in records.values():local_delta(rec["world"],(0,0,0))
 a=bounds(before);need(all(abs(x)<=10000 for row in a for x in row));size=[v-u for u,v in zip(*a)];need(all(x>1e-8 for x in size))
 center=[(a[0][k]+a[1][k])/2 for k in range(3)];scale=[t/x for t,x in zip(targets,size)];need(all(.001<=x<=1000 for x in scale) and (any(abs(x-1)>1e-9 for x in scale) or ground and abs(a[0][1])>1e-8))
 shift=[c-c*s for c,s in zip(center,scale)]
 if ground:shift[1]=-a[0][1]*scale[1]
 expect=[tuple(tuple(p[k]*scale[k]+shift[k] for k in range(3)) for p in t) for t in before]
 nodes=doc["nodes"];roots=doc["scenes"][0]["nodes"];name="Bob independent dimensions";names={p.get("name") for p in nodes}
 while name in names:name+="_"
 doc["scenes"][0]["nodes"]=[len(nodes)];nodes.append({"name":name,"scale":scale,"translation":shift,"children":roots})
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);total=20+len(js)+len(chunk);need(total<=CAP)
 out=struct.pack("<4sIII4s",b"glTF",2,total,len(js),b"JSON")+js+chunk
 after=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=after);need(len(after)==len(before) and parse(out)[1]==chunk)
 need(all(math.isclose(x,y,rel_tol=1e-9,abs_tol=1e-7) for t,u in zip(after,expect) for p,q in zip(t,u) for x,y in zip(p,q)))
 b=bounds(after);dims=[v-u for u,v in zip(*b)];need(all(math.isclose(g,t,rel_tol=1e-9,abs_tol=1e-7) for g,t in zip(dims,targets)) and (not ground or abs(b[0][1])<=1e-7))
 png=raster(after,"iso");r={"source_sha256":sha(raw),"output_sha256":sha(out),"bin_sha256":sha(chunk[8:]),"bin_unchanged":True,"scale_xyz":scale,"pivot_before_m":center,"translation_m":shift,"grounded_y0":ground,"bounds_before":a,"bounds_after":b,"dimensions_before_m":size,"dimensions_after_m":dims,"targets_m":targets,"triangles":len(after),"nodes_preserved":len(nodes)-1,"preview":"geometry_only"}
 f=io.BytesIO()
 with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 need(len(f.getvalue())<=8*1024*1024)
 return f.getvalue(),png,r
def answer(r):return "Dopasowałem niezależne wymiary GLB (X/Y/Z świata glTF, Y to wysokość): "+ " × ".join(f"{x*100:.2f}" for x in r["dimensions_after_m"])+" cm. Zastosowałem niezależną skalę; tekstury zmieniają rozmiar wraz z geometrią. "+("Najniższy punkt ustawiony na Y=0. " if r["grounded_y0"] else "")+f"Sprawdziłem wszystkie {r['triangles']} trójkąty; hierarchia i osadzone dane geometrii, UV i materiałów bez zmian. Skala zapisana w nowym nadrzędnym węźle; podgląd bez tekstur. Oryginał zachowany, ZIP zawiera nowy GLB."
def handle(chat,cmd):
 if not cmd:return chat.result(BAD)
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".glb"})
  with path.open("rb") as f:raw=f.read(CAP+1)
  a,png,r=build(raw,*cmd[1:]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
