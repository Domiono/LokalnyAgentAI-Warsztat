"""Fit a static, self-contained GLB to a real height and ground, preserving BIN."""
import base64,io,json,math,re,struct,zipfile,zlib
from program_adapters import safe_path
from glb_scene060 import inspect
from glb_preview060 import raster
BAD="Nie przygotowałem kopii GLB. Wymagam statycznego samodzielnego GLB 2.0 do 6 MiB, jednej sceny, bez animacji, skinningu, morphów i rozszerzeń; wysokość 1–10000 cm, skala 0,001–1000 i do 20 tys. trójkątów."
CAP=6*1024*1024
def request(t):
 m=re.fullmatch(r"(?iu)(?:dopasuj|przeskaluj)\s+model\s+GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+do\s+(?:wysokości|wysokosci)\s+([0-9]{1,5})\s*cm(\s+i\s+ustaw\s+na\s+ziemi)?[?!]?",t.strip())
 return (m[1],int(m[2]),bool(m[3])) if m else None
def check(o,depth=0):
 if depth>64:raise ValueError(BAD)
 if isinstance(o,dict):
  for k,v in o.items():
   if k in ("uri","skin","skins","animations","weights","targets","camera","cameras","extensions","extensionsUsed","extensionsRequired"):raise ValueError(BAD)
   check(v,depth+1)
 elif isinstance(o,list):
  for v in o:check(v,depth+1)
def parse(raw):
 if not 28<=len(raw)<=CAP:raise ValueError(BAD)
 magic,ver,size,n,kind=struct.unpack_from("<4sIII4s",raw)
 if (magic,ver,size,kind)!=(b"glTF",2,len(raw),b"JSON") or n%4 or n>2000000 or 28+n>len(raw):raise ValueError(BAD)
 doc=json.loads(raw[20:20+n].decode("utf8"))
 if not isinstance(doc,dict) or doc.get("asset",{}).get("version")!="2.0" or len(doc.get("scenes",[]))!=1 or doc.get("scene",0)!=0:raise ValueError(BAD)
 check(doc)
 return doc,raw[20+n:]
def fit(raw,cm,ground):
 if not 1<=cm<=10000:raise ValueError(BAD)
 doc,binchunk=parse(raw);m={};inspect(lambda i,n:raw[i:i+n],len(raw),metrics=m)
 height=m["dims"][1];target=cm/100
 if height<=1e-10:raise ValueError(BAD)
 scale=target/height
 if not .001<=scale<=1000:raise ValueError(BAD)
 nodes=doc["nodes"];roots=doc["scenes"][0]["nodes"]
 wrapper={"name":"Bob uniform fit","scale":[scale]*3,"children":roots}
 if ground:wrapper["translation"]=[0,-m["lo"][1]*scale,0]
 doc["scenes"][0]["nodes"]=[len(nodes)];nodes.append(wrapper)
 js=json.dumps(doc,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
 out=struct.pack("<4sIII4s",b"glTF",2,20+len(js)+len(binchunk),len(js),b"JSON")+js+binchunk
 if len(out)>CAP:raise ValueError(BAD)
 new={};tri=[];inspect(lambda i,n:out[i:i+n],len(out),triangles=tri,metrics=new)
 if not all(math.isclose(x,y*scale,rel_tol=1e-8,abs_tol=1e-8) for x,y in zip(new["dims"],m["dims"])) or not math.isclose(new["dims"][1],target,abs_tol=1e-8) or (ground and abs(new["lo"][1])>1e-8) or new["triangles"]!=m["triangles"]:raise ValueError(BAD)
 png=raster(tri,"iso")
 report={"original_dims_m":m["dims"],"new_dims_m":new["dims"],"original_min_y_m":m["lo"][1],"new_min_y_m":new["lo"][1],"scale":scale,"triangles":new["triangles"],"bin_unchanged":True}
 return out,png,report
def answer(r,ground):
 return ("Przygotowałem kopię GLB: wysokość %.3f → %.3f m, skala jednolita %.4f, minimum Y %.3f m. "%(r["original_dims_m"][1],r["new_dims_m"][1],r["scale"],r["new_min_y_m"])+("Model ustawiony na Y=0. " if ground else "")+"Zachowane proporcje, geometria i osadzone dane materiałów (BIN bez zmian); dodana transformacja nadrzędna. Podgląd bez tekstur; nie testowałem silnika gry. Oryginał bez zmian. Pobierz ZIP z model.glb i pomiarem.")
def handle(chat,cmd):
 path,cm,ground=cmd
 try:
  p=safe_path(chat.s.w.root,path,{".glb"})
  with p.open("rb") as f:raw=f.read(CAP+1)
  out,png,r=fit(raw,cm,ground);b=io.BytesIO()
  with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
  return chat.result(answer(r,ground),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(b.getvalue()).decode())
 except (OSError,ValueError,TypeError,KeyError,IndexError,OverflowError,UnicodeError,struct.error,zlib.error,RecursionError):return chat.result(BAD)
