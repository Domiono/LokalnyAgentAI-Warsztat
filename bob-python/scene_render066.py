"""Portable, bounded studio-image job for a user's original static GLB."""
import base64,hashlib,io,json,math,os,re,secrets,struct,subprocess,tempfile,zipfile,zlib
from pathlib import Path
from glb_fit062 import parse,CAP
from glb_scene060 import inspect
from glb_preview060 import raster
from png_alpha056 import decode
from jpeg_info056 import inspect_stream
from program_adapters import safe_path
from artifact_photo import MAX_ZIP
import scene_hdri067 as hdri
BAD="Nie przygotowałem renderu sceny. Wymagam samodzielnego statycznego GLB 2.0 do 6 MiB, do 20 tys. trójkątów, małych osadzonych tekstur PNG/JPG, bez animacji, rozszerzeń i plików zewnętrznych. Oryginał bez zmian."
INVALID="Nie wczytałem przenośnego zadania renderu. Wymagam ZIP z model.glb, render.json i preview.png (oraz environment.hdr dla HDRI), niezmienionych hashy i poprawnego profilu 512 px."
PREPARED="Przygotowałem przenośne zadanie renderu sceny 512 × 512. Załączony podgląd pokazuje wyłącznie geometrię, nie gotowy render. ZIP zawiera oryginalny GLB i receptę. W Windows wczytaj zadanie lub potwierdź użycie zaufanego Blendera, aby otrzymać rzeczywisty render. Nic nie wysyłam do internetu."
VIEW={"z przodu":"front","z tylu":"back","z tyłu":"back","z lewej":"left","z prawej":"right","z gory":"top","z góry":"top","z ukosa":"threequarter"}
LIGHT={"studyjne":"studio","cieple":"warm","ciepłe":"warm","miekkie":"soft","miękkie":"soft"}
P=re.compile(r"(?iu)(?:przygotuj|zrób|zrob|wyrenderuj)\s+(?:mi\s+)?render\s+(?:sceny\s+)?GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(z przodu|z ty[lł]u|z lewej|z prawej|z g[óo]ry|z ukosa)\s+[śs]wiat[lł]o\s+(studyjne|ciep[lł]e|mi[ęe]kkie)[?!]?")
HDR=re.compile(r"(?iu)(?:przygotuj|zrób|zrob|wyrenderuj)\s+(?:mi\s+)?render\s+(?:sceny\s+)?GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+(z przodu|z ty[lł]u|z lewej|z prawej|z g[óo]ry|z ukosa)\s+[śs]wiat[lł]o\s+HDRI\s+([A-Za-z0-9_./-]{1,160}\.hdr)[?!]?")
I=re.compile(r"(?iu)(?:wczytaj|zaimportuj)\s+zadanie\s+renderu\s+sceny\s+z\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.zip)[?!]?")
def request(text):
 m=P.fullmatch(text.strip())
 if m:return ("prepare",m[1],VIEW[m[2].lower()],LIGHT[m[3].lower()])
 m=HDR.fullmatch(text.strip())
 if m:return ("prepare_hdri",m[1],VIEW[m[2].lower()],m[3])
 m=I.fullmatch(text.strip());return ("import",m[1]) if m else None
def sha(data):return hashlib.sha256(data).hexdigest()
def pairs(values):
 d={}
 for k,v in values:
  if k in d:raise ValueError(INVALID)
  d[k]=v
 return d
def recipe(raw,view,light):
 if view not in VIEW.values() or light not in LIGHT.values():raise ValueError(INVALID)
 return {"version":1,"source_sha256":sha(raw),"camera":view,"lighting":light,"width":512,"height":512,"samples":48}
def recipe_hdri(raw,view,env):
 if view not in VIEW.values():raise ValueError(INVALID)
 return {"version":2,"source_sha256":sha(raw),"camera":view,"lighting":"hdri","width":512,"height":512,"samples":48,"hdri_sha256":sha(env),"hdri_size":hdri.check(env)}
def scene(raw):
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000:raise ValueError(BAD)
 json.loads(raw[20:20+n],object_pairs_hook=pairs)
 tris=[];m={};inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tris,metrics=m)
 if not 1<=len(tris)<=20000 or max(m["dims"])<.001 or max(m["dims"])>100 or any(abs(v)>100 for v in m["lo"]+m["hi"]):raise ValueError(BAD)
 imgs=doc.get("images",[])
 if not isinstance(imgs,list) or len(imgs)>8:raise ValueError(BAD)
 data=chunk[8:];total=0;verified_dimensions={}
 for im in imgs:
  if not isinstance(im,dict) or set(im)-{"mimeType","bufferView","name","extras"}:raise ValueError(BAD)
  idx=im["bufferView"]
  if type(idx) is not int or not 0<=idx<len(doc["bufferViews"]):raise ValueError(BAD)
  v=doc["bufferViews"][idx]
  if type(v.get("buffer")) is not int or v["buffer"]!=0 or "byteStride" in v:raise ValueError(BAD)
  start=v.get("byteOffset",0);length=v["byteLength"]
  if type(start) is not int or type(length) is not int or start<0 or length<16 or start+length>doc["buffers"][0]["byteLength"]:raise ValueError(BAD)
  # Exact immutable payload identity within this one validated GLB.
  # Aliases still have their own metadata checks and count toward logical
  # texel limits; only redundant image validation is skipped.
  mime=im["mimeType"]
  if mime not in ("image/png","image/jpeg"):raise ValueError(BAD)
  key=(start,length,mime);dimensions=verified_dimensions.get(key)
  if dimensions is None:
   b=data[start:start+length]
   if mime=="image/png":w,h=decode(b)[:2]
   else:
    w,h,p,c,_,ori=inspect_stream(io.BytesIO(b))
    if p!=8 or c not in (1,3) or ori not in (None,1) or not b.endswith(b"\xff\xd9"):raise ValueError(BAD)
   if not 1<=w<=1024 or not 1<=h<=1024:raise ValueError(BAD)
   verified_dimensions[key]=(w,h)
  else:w,h=dimensions
  total+=w*h
  if total>4*1024*1024:raise ValueError(BAD)
 return tris,m,{"embedded_images":len(imgs),"decoded_texels_bound":total}
def checked(raw,r,env=None):
 if not isinstance(r,dict) or any(type(r.get(k)) is not int for k in ("version","width","height","samples")):raise ValueError(INVALID)
 expected=recipe_hdri(raw,r["camera"],env) if env is not None else recipe(raw,r["camera"],r["lighting"])
 if expected!=r:raise ValueError(INVALID)
 return r
def prepare_archive(raw,r,env=None):
 checked(raw,r,env);tris,m,images=scene(raw)
 png=raster(tris,"iso");b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",raw);z.writestr("render.json",json.dumps(r,sort_keys=True));z.writestr("preview.png",png)
  if env is not None:z.writestr("environment.hdr",env)
 blob=b.getvalue()
 if len(blob)>MAX_ZIP:raise ValueError(BAD)
 return blob,png
def imported_full(blob):
 if not 1<=len(blob)<=MAX_ZIP:raise ValueError(INVALID)
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  fs=z.infolist();names={f.filename for f in fs};required={"model.glb","render.json","preview.png"}
  if len(fs)!=len(names) or names not in (required,required|{"environment.hdr"}) or any(f.flag_bits&1 for f in fs):raise ValueError(INVALID)
  if not 1<=z.getinfo("model.glb").file_size<=CAP or not 1<=z.getinfo("render.json").file_size<=1024 or not 1<=z.getinfo("preview.png").file_size<=6*1024*1024:raise ValueError(INVALID)
  env=None
  if "environment.hdr" in names:
   if not 1<=z.getinfo("environment.hdr").file_size<=hdri.CAP:raise ValueError(INVALID)
   env=z.read("environment.hdr")
  raw=z.read("model.glb");r=json.loads(z.read("render.json"),object_pairs_hook=pairs)
 return raw,checked(raw,r,env),env
def imported(blob):
 raw,r,env=imported_full(blob)
 if env is not None:raise ValueError(INVALID)
 return raw,r
def handle(chat,cmd):
 try:
  is_prepare=cmd[0] in ("prepare","prepare_hdri")
  path=safe_path(chat.s.w.root,cmd[1],{".glb"} if is_prepare else {".zip"})
  with path.open("rb") as f:raw=f.read((CAP if is_prepare else MAX_ZIP)+1)
  env=None
  if cmd[0]=="prepare":r=recipe(raw,cmd[2],cmd[3])
  elif cmd[0]=="prepare_hdri":
   path=safe_path(chat.s.w.root,cmd[3],{".hdr"})
   with path.open("rb") as f:env=f.read(hdri.CAP+1)
   r=recipe_hdri(raw,cmd[2],env)
  else:raw,r,env=imported_full(raw)
  blob,png=prepare_archive(raw,r,env);anchor={"kind":"local_scene_render066","job_id":secrets.token_hex(12),"recipe":r,"archive_sha256":sha(blob)}
  message=PREPARED+(" Dołączyłem sprawdzoną mapę HDRI; rzeczywiste oświetlenie zostanie obliczone przez Blender." if env is not None else "")
  return chat.result(message,anchor=anchor,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,zipfile.BadZipFile,struct.error,zlib.error,RecursionError):return chat.result(hdri.BAD if cmd[0]=="prepare_hdri" else BAD if cmd[0]=="prepare" else INVALID)
def current(a):
 if not isinstance(a,dict) or a.get("kind")!="local_scene_render066" or not re.fullmatch("[a-f0-9]{24}",str(a.get("job_id",""))) or not re.fullmatch("[a-f0-9]{64}",str(a.get("archive_sha256",""))):return None
 r=a.get("recipe")
 if not isinstance(r,dict) or r.get("camera") not in VIEW.values() or r.get("width")!=512 or r.get("height")!=512 or r.get("samples")!=48 or not re.fullmatch("[a-f0-9]{64}",str(r.get("source_sha256",""))):return None
 keys={"version","source_sha256","camera","lighting","width","height","samples"}
 if r.get("version")==1:
  if set(r)!=keys or r.get("lighting") not in LIGHT.values():return None
 elif r.get("version")==2:
  size=r.get("hdri_size")
  if set(r)!=keys|{"hdri_sha256","hdri_size"} or r.get("lighting")!="hdri" or not re.fullmatch("[a-f0-9]{64}",str(r.get("hdri_sha256",""))) or not isinstance(size,list) or len(size)!=2 or not all(type(v) is int for v in size) or not 4<=size[1]<=512 or size[0]!=size[1]*2:return None
 else:return None
 return {"job_id":a["job_id"],"recipe":r}
def render_job(raw,r,engine,hdri_raw=None,*,before_compute=None):
 checked(raw,r,hdri_raw);_,m,images=scene(raw)
 exe=Path(engine).expanduser().resolve(strict=True)
 if not exe.is_file() or exe.name.lower() not in ("blender","blender.exe"):raise ValueError("Wybierz zaufany Blender.")
 if before_compute is not None:before_compute()
 from model_profiles import available_windows_ram
 available=available_windows_ram()
 if available is not None and available<2*1024**3:raise ValueError("Za mało wolnego RAM na lokalny render.")
 script=Path(__file__).with_name("scene_render_engine066.py").resolve(strict=True)
 with tempfile.TemporaryDirectory(prefix="bob-render-") as td:
  d=Path(td);model=d/"model.glb";config=d/"render.json";model.write_bytes(raw);config.write_text(json.dumps(r),encoding="utf-8")
  cmd=[str(exe),"--background","--factory-startup","--disable-autoexec","--python-exit-code","17","-t","4","--python",str(script),"--",str(model),str(config),str(d)]
  if hdri_raw is not None:(d/"environment.hdr").write_bytes(hdri_raw)
  env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","PASSWORD","API_KEY","SECRET"))}
  try:
   with (d/"render.log").open("wb") as log:result=subprocess.run(cmd,cwd=d,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
  except subprocess.TimeoutExpired:raise ValueError("Blender nie zakończył w limicie 4 minut.")
  if result.returncode!=0:raise ValueError("Blender nie potwierdził renderu; nic nie dołączam.")
  f=d/"image.png";report=d/"report.json"
  if not f.is_file() or f.is_symlink() or not 1<=f.stat().st_size<=6*1024*1024 or not report.is_file() or report.is_symlink() or not 1<=report.stat().st_size<=8192:raise ValueError("Brak potwierdzonego renderu.")
  png=f.read_bytes();w,h,c,pix,*_=decode(png)
  if (w,h)!=(512,512) or c not in (3,4) or max(pix[i] for i in range(0,len(pix),c))-min(pix[i] for i in range(0,len(pix),c))<10:raise ValueError("Niepotwierdzony obraz renderu.")
  actual=json.loads(report.read_bytes(),object_pairs_hook=pairs)
  if actual.get("recipe")!=r or actual.get("source_sha256")!=sha(raw) or actual.get("image_sha256")!=sha(png) or actual.get("triangles")!=m["triangles"] or actual.get("engine")!="CYCLES" or actual.get("device")!="CPU" or model.read_bytes()!=raw:raise ValueError("Render lub model uległ zmianie; wynik odrzucony.")
  if hdri_raw is not None and (actual.get("environment_sha256")!=r["hdri_sha256"] or actual.get("environment_size")!=r["hdri_size"] or (d/"environment.hdr").read_bytes()!=hdri_raw or actual.get("lighting_actual")!="HDRI"):raise ValueError("Niepotwierdzone oświetlenie HDRI.")
  frame=actual.get("subject_frame_bounds");dims=actual.get("asset_dims_m")
  expected=[m["dims"][0],m["dims"][2],m["dims"][1]]
  if not isinstance(frame,list) or len(frame)!=4 or not all(type(v) in (float,int) and math.isfinite(v) for v in frame) or min(frame[:2])<.05 or max(frame[2:])>.95 or max(frame[2]-frame[0],frame[3]-frame[1])<.4 or not isinstance(dims,list) or len(dims)!=3 or not all(type(v) in (float,int) and math.isfinite(v) and math.isclose(v,e,rel_tol=1e-5,abs_tol=1e-5) for v,e in zip(dims,expected)):raise ValueError("Niepotwierdzone kadrowanie lub geometria renderu.")
  actual["embedded_image_limits"]=images
  actual["sha256"]=actual["image_sha256"]
  blob=io.BytesIO()
  with zipfile.ZipFile(blob,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("image.png",png);z.writestr("report.json",json.dumps(actual))
  return png,blob.getvalue(),actual
def render(state,request):
 chat=state.chat;a=chat.last_anchor();p=current(a)
 if not p or request.get("job_id")!=p["job_id"] or request.get("confirmation") is not True:raise ValueError("Zatwierdź aktualne zadanie renderu sceny.")
 engine=request.get("engine")
 if not isinstance(engine,str) or not engine.strip():raise ValueError("Wskaż zaufany zainstalowany Blender.")
 # Latest anchor and media pair must be the same unchanged approved job.
 row=chat.db.execute("SELECT a.detail,m.archive FROM chat_anchors a JOIN chat_media m ON a.message_id=m.message_id ORDER BY a.message_id DESC LIMIT 1").fetchone()
 if not row or json.loads(row[0])!=a or not isinstance(row[1],bytes) or sha(row[1])!=a["archive_sha256"]:raise ValueError("Zadanie renderu zmieniło się.")
 raw,r,hdri_raw=imported_full(row[1])
 if r!=p["recipe"]:raise ValueError("Recepta renderu zmieniła się.")
 from managed_engine import ManagedEngine
 if isinstance(state.agent.model,ManagedEngine):
  from heavy_local068 import release_owned
  png,blob,report=render_job(raw,r,engine,hdri_raw,before_compute=lambda:release_owned(state.agent.model))
 else:png,blob,report=render_job(raw,r,engine,hdri_raw) if hdri_raw is not None else render_job(raw,r,engine)
 if current(chat.last_anchor())!=p:raise ValueError("Zadanie zmieniło się podczas renderowania.")
 return chat.result("Blender wyrenderował rzeczywisty obraz sceny 3D 512 × 512 (Cycles CPU, "+str(report["triangles"])+" trójkątów). "+("Oświetlenie HDRI obliczone z Twojej mapy. " if hdri_raw is not None else "")+"Zachowano oryginalny model i jego materiały; to render 3D, nie zdjęcie z aparatu. ZIP zawiera obraz i raport.",anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
