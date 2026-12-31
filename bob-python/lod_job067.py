"""Portable bounded static mesh simplification; Blender executes only on explicit approval."""
import base64,io,json,math,os,re,secrets,struct,subprocess,tempfile,zipfile,zlib
from pathlib import Path
from scene_render066 import scene,sha,pairs
from glb_fit062 import parse,CAP
from glb_preview060 import raster
from artifact_photo import MAX_ZIP
from program_adapters import safe_path
BAD="Nie przygotowałem LOD. Potrzebuję jednego statycznego GLB z jedną siatką trójkątów, jednym materiałem, normalnymi i UV0; do 20 tys. trójkątów i 6 MiB, cel mniejszy od oryginału. Oryginał bez zmian."
PREPARED="Przygotowałem przenośne zadanie uproszczenia LOD. Podgląd pokazuje geometrię oryginału, nie wynik. W Windows zatwierdź użycie zaufanego Blendera. Wynik otrzymasz tylko po pomiarze odchylenia powierzchni, UV, obrysu oraz potwierdzeniu oryginalnego materiału i osadzonych tekstur."
HELD="Blender nie potwierdził tolerancji, materiału lub wyniku uproszczenia LOD. Zwiększ docelową liczbę trójkątów. Nie dołączam niezweryfikowanego modelu; oryginał bez zmian."
P=re.compile(r"(?iu)(?:przygotuj|zrób|zrob)\s+LOD\s+(?:modelu\s+)?GLB\s+([A-Za-z0-9_./-]{1,160}\.glb)\s+do\s+(\d{1,5})\s+tr[oó]jk[aą]t[oó]w[?!]?")
I=re.compile(r"(?iu)(?:wczytaj|zaimportuj)\s+zadanie\s+LOD\s+z\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.zip)[?!]?")
def request(text):
 m=P.fullmatch(text.strip())
 if m:return ("prepare",m[1],int(m[2]))
 m=I.fullmatch(text.strip());return ("import",m[1]) if m else None
def profile(raw):
 tris,m,_=scene(raw);d,c=parse(raw)
 if len(d["nodes"])!=1 or d["nodes"][0].get("children") or d["nodes"][0].get("mesh")!=0 or d["scenes"][0]["nodes"]!=[0] or len(d["meshes"])!=1 or len(d["meshes"][0]["primitives"])!=1 or len(d.get("materials",[]))!=1:raise ValueError(BAD)
 p=d["meshes"][0]["primitives"][0]
 if p.get("mode",4)!=4 or p.get("material")!=0 or set(p["attributes"])!={"POSITION","NORMAL","TEXCOORD_0"}:raise ValueError(BAD)
 for name,i in p["attributes"].items():
  a=d["accessors"][i]
  if a.get("componentType")!=5126 or a["type"]!=("VEC2" if name=="TEXCOORD_0" else "VEC3") or a.get("normalized") or "sparse" in a:raise ValueError(BAD)
 return tris,m
def recipe(raw,n):
 tris,_=profile(raw)
 if type(n) is not int or not 4<=n<=10000 or n>=len(tris):raise ValueError(BAD)
 return {"source_sha256":sha(raw),"target":n}
def checked(raw,r):
 if not isinstance(r,dict) or r!=recipe(raw,r["target"]):raise ValueError(BAD)
 return r
def material_signature(raw):
 d,c=parse(raw);b=c[8:];imgs=[]
 for im in d.get("images",[]):
  v=d["bufferViews"][im["bufferView"]];off=v.get("byteOffset",0);imgs.append((im["mimeType"],sha(b[off:off+v["byteLength"]])))
 return (d["materials"],d.get("textures",[]),d.get("samplers",[]),imgs)
def bundle(raw,r):
 checked(raw,r);tris,_=profile(raw);preview=raster(tris,"iso");out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",raw);z.writestr("lod.json",json.dumps(r));z.writestr("preview.png",preview)
 blob=out.getvalue()
 if len(blob)>MAX_ZIP:raise ValueError(BAD)
 return blob,preview
def imported(blob):
 if not 1<=len(blob)<=MAX_ZIP:raise ValueError(BAD)
 with zipfile.ZipFile(io.BytesIO(blob)) as z:
  fs=z.infolist()
  if len(fs)!=3 or {f.filename for f in fs}!={"model.glb","lod.json","preview.png"} or any(f.flag_bits&1 for f in fs):raise ValueError(BAD)
  for n,b in (("model.glb",CAP),("lod.json",1024),("preview.png",6*1024*1024)):
   if not 1<=z.getinfo(n).file_size<=b:raise ValueError(BAD)
  raw=z.read("model.glb");r=json.loads(z.read("lod.json"),object_pairs_hook=pairs)
 return raw,checked(raw,r)
def handle(chat,cmd):
 try:
  prepare=cmd[0]=="prepare";p=safe_path(chat.s.w.root,cmd[1],{".glb"} if prepare else {".zip"})
  with p.open("rb") as f:raw=f.read((CAP if prepare else MAX_ZIP)+1)
  if prepare:r=recipe(raw,cmd[2])
  else:raw,r=imported(raw)
  blob,png=bundle(raw,r);a={"kind":"local_lod067","job_id":secrets.token_hex(12),"recipe":r,"archive_sha256":sha(blob)}
  return chat.result(PREPARED,anchor=a,photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,zipfile.BadZipFile,struct.error,zlib.error,RecursionError):return chat.result(BAD)
def current(a):
 if not isinstance(a,dict) or a.get("kind")!="local_lod067" or not re.fullmatch("[a-f0-9]{24}",str(a.get("job_id",""))) or not re.fullmatch("[a-f0-9]{64}",str(a.get("archive_sha256",""))):return None
 r=a.get("recipe")
 if not isinstance(r,dict) or set(r)!={"source_sha256","target"} or not re.fullmatch("[a-f0-9]{64}",str(r.get("source_sha256",""))) or type(r["target"]) is not int or not 4<=r["target"]<=10000:return None
 return {"job_id":a["job_id"],"recipe":r}
def simplify(raw,r,engine):
 checked(raw,r);before,_=profile(raw)
 exe=Path(engine).expanduser().resolve(strict=True)
 if not exe.is_file() or exe.name.lower() not in ("blender","blender.exe"):raise ValueError("Wybierz zaufany Blender.")
 from model_profiles import available_windows_ram
 ram=available_windows_ram()
 if ram is not None and ram<2*1024**3:raise ValueError("Za mało wolnego RAM na lokalne uproszczenie.")
 script=Path(__file__).with_name("lod_engine067.py").resolve(strict=True)
 with tempfile.TemporaryDirectory(prefix="bob-lod-") as td:
  d=Path(td);model=d/"source.glb";config=d/"lod.json";out=d/"model.glb";report=d/"lod_report.json";model.write_bytes(raw);config.write_text(json.dumps(r))
  env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","PASSWORD","API_KEY","SECRET"))}
  try:
   with (d/"log").open("wb") as log:ret=subprocess.run([str(exe),"--background","--factory-startup","--disable-autoexec","--python-exit-code","17","-t","4","--python",str(script),"--",str(model),str(config),str(out)],cwd=d,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=180)
  except subprocess.TimeoutExpired:raise ValueError(HELD)
  if ret.returncode or not out.is_file() or out.is_symlink() or not 1<=out.stat().st_size<=CAP or not report.is_file() or report.is_symlink() or not 1<=report.stat().st_size<=8192:raise ValueError(HELD)
  data=out.read_bytes();actual=json.loads(report.read_bytes(),object_pairs_hook=pairs)
  after,_=profile(data)
  if model.read_bytes()!=raw or actual.get("recipe")!=r or actual.get("source_sha256")!=sha(raw) or actual.get("output_sha256")!=sha(data) or actual.get("triangles_before")!=len(before) or actual.get("triangles_after")!=len(after) or not 4<=len(after)<=r["target"]<len(before) or actual.get("sample_count")!=7*(len(before)+len(after)) or material_signature(raw)!=material_signature(data):raise ValueError(HELD)
  for name,limit in (("max_sample_surface_distance_relative",.02),("max_uv_distance",.05),("bounds_change_relative",.01)):
   v=actual.get(name)
   if type(v) not in (int,float) or not math.isfinite(v) or not 0<=v<=limit:raise ValueError(HELD)
  actual["material_and_texture_bytes_preserved"]=True
  png=raster(after,"iso");blob=io.BytesIO()
  with zipfile.ZipFile(blob,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr("model.glb",data);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(actual))
  return png,blob.getvalue(),actual
def execute(state,request):
 chat=state.chat;a=chat.last_anchor();p=current(a)
 if not p or request.get("job_id")!=p["job_id"] or request.get("confirmation") is not True:raise ValueError("Zatwierdź aktualne zadanie LOD.")
 engine=request.get("engine")
 if not isinstance(engine,str) or not engine.strip():raise ValueError("Wskaż zaufany zainstalowany Blender.")
 row=chat.db.execute("SELECT a.detail,m.archive FROM chat_anchors a JOIN chat_media m ON a.message_id=m.message_id ORDER BY a.message_id DESC LIMIT 1").fetchone()
 if not row or json.loads(row[0])!=a or not isinstance(row[1],bytes) or sha(row[1])!=a["archive_sha256"]:raise ValueError("Zadanie LOD zmieniło się.")
 raw,r=imported(row[1])
 if r!=p["recipe"]:raise ValueError("Recepta LOD zmieniła się.")
 try:png,blob,report=simplify(raw,r,engine)
 except (OSError,ValueError,TypeError,KeyError,AttributeError,IndexError,OverflowError,UnicodeError,zipfile.BadZipFile,struct.error,zlib.error,RecursionError):return chat.result(HELD)
 if current(chat.last_anchor())!=p:raise ValueError("Zadanie zmieniło się podczas uproszczenia.")
 return chat.result(f"Blender uprościł siatkę z {report['triangles_before']} do {report['triangles_after']} trójkątów. Sprawdziłem próbki powierzchni w obie strony i UV oraz zachowanie materiału i bajtów tekstur. Podgląd geometryczny, oryginał bez zmian.",anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(blob).decode())
