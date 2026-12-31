"""Non-destructive rigid orientation of a complete static GLB hierarchy."""
import base64,hashlib,io,json,math,re,struct,zipfile,zlib
from glb_fit062 import parse,CAP
from glb_scene060 import inspect,matrix,point
from glb_relative_place066 import bounds,ranges,local_delta
from glb_index_exact065 import unique
from glb_preview060 import raster
from program_adapters import safe_path
BAD="Nie obróciłem modelu GLB. Wymagam kompletnej statycznej sceny bez animacji, rozszerzeń i bez osobliwych transformacji, kąta od 0,01 do 180 stopni (także ujemnego) oraz osi X/Y/Z świata glTF. Limit 6 MiB i 20 tys. trójkątów. Oryginał bez zmian."
RE=re.compile(r"(?iu)(?:obróć|obroc|przekręć|przekrec)\s+(?:cały|caly)\s+model\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+o\s+(-?[0-9]{1,3}(?:[.,][0-9]{1,2})?)\s*(?:stopni|stopnie|°)\s+(?:wokół|wokol)\s+osi\s+([XYZ])(?:,?\s+i?\s*(?:postaw|ustaw)\s+na\s+(?:podłożu|podlozu|ziemi))?[?!]?")
def request(text):
 m=RE.fullmatch(text.strip())
 if not m:return None
 return m[1],float(m[2].replace(",",".")),m[3].upper(),bool(re.search(r"(?iu)(?:postaw|ustaw)\s+na\s+(?:podłożu|podlozu|ziemi)",m[0]))
def need(b):
 if not b:raise ValueError(BAD)
def sha(x):return hashlib.sha256(x).hexdigest()
def build(raw,angle,axis,ground):
 need(axis in "XYZ" and len(axis)==1 and .01<=abs(angle)<=180)
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0];need(n<=80000)
 json.loads(raw[20:20+n],object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError(BAD)))
 before=[];inspect(lambda i,n:raw[i:i+n],len(raw),triangles=before);records,total=ranges(doc);need(total==len(before) and len(records)==len(doc["nodes"]) and 0<len(before)<=20000 and len(records)<1000)
 # Inspect every hierarchy transform for invertibility; preserve its encoding.
 for rec in records.values():local_delta(rec["world"],(0,0,0))
 a=bounds(before);need(all(abs(x)<=10000 for row in a for x in row));center=[(a[0][k]+a[1][k])/2 for k in range(3)]
 q=[0.,0.,0.,math.cos(math.radians(angle)/2)];q["XYZ".index(axis)]=math.sin(math.radians(angle)/2);rot=matrix({"rotation":q});c=point(rot,center);shift=[u-v for u,v in zip(center,c)]
 expect=[tuple(tuple(v+d for v,d in zip(point(rot,p),shift)) for p in t) for t in before]
 floor=bounds(expect)[0][1]
 if ground:
  shift[1]-=floor;expect=[tuple((p[0],p[1]-floor,p[2]) for p in t) for t in expect]
 nodes=doc["nodes"];roots=doc["scenes"][0]["nodes"];name="Bob rigid orientation";names={p.get("name") for p in nodes}
 while name in names:name+="_"
 doc["scenes"][0]["nodes"]=[len(nodes)];nodes.append({"name":name,"rotation":q,"translation":shift,"children":roots})
 js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4);size=20+len(js)+len(chunk);need(size<=CAP)
 out=struct.pack("<4sIII4s",b"glTF",2,size,len(js),b"JSON")+js+chunk
 after=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=after);need(len(after)==len(before) and parse(out)[1]==chunk)
 need(all(math.isclose(x,y,rel_tol=1e-9,abs_tol=1e-7) for t,u in zip(after,expect) for p,q1 in zip(t,u) for x,y in zip(p,q1)))
 b=bounds(after);need(not ground or abs(b[0][1])<=1e-7)
 png=raster(after,"iso");r={"source_sha256":sha(raw),"output_sha256":sha(out),"bin_sha256":sha(chunk[8:]),"bin_unchanged":True,"world_axis":axis,"angle_deg":angle,"pivot_before_m":center,"translation_m":shift,"grounded_y0":ground,"bounds_before":a,"bounds_after":b,"triangles":len(after),"nodes_preserved":len(nodes)-1,"preview":"geometry_only"}
 f=io.BytesIO()
 with zipfile.ZipFile(f,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 need(len(f.getvalue())<=8*1024*1024)
 return f.getvalue(),png,r
def answer(r):return f"Obróciłem cały model GLB o {r['angle_deg']:g}° wokół osi {r['world_axis']} świata glTF (Y w górę), względem środka wcześniejszego obrysu. "+("Po obrocie najniższy punkt ustawiony na Y=0. " if r["grounded_y0"] else "")+f"Sprawdziłem wszystkie {r['triangles']} trójkąty; hierarchia i osadzone dane geometrii, UV i materiałów bez zmian. Dodana sztywna transformacja nadrzędna. ZIP zawiera nowy GLB i podgląd bez tekstur; oryginał zachowany."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".glb"})
  with path.open("rb") as f:raw=f.read(CAP+1)
  a,png,r=build(raw,*cmd[1:]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
