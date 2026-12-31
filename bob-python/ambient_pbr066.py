"""Explicit CC0 ambientCG 1K PBR material import; exact provider allowlist."""
import base64,collections,hashlib,io,json,re,stat,time,urllib.parse,zipfile,zlib,struct
from public_web import check_cooldown,pinned_ip,PinnedHTTPS,record_rate_limit,read_body
from jpeg_info056 import inspect_stream
from png_alpha056 import decode
import research_stop059
BAD="Nie pobrałem potwierdzonego materiału ambientCG. Podaj identyfikator materiału, np. Concrete034; wymagana kompletna wersja 1K JPG z mapami Color, NormalGL i Roughness. Serwer może być chwilowo niedostępny. Żadne pliki projektu nie zostały zmienione."
HOST="ambientcg.com";CDN="acg-download.struffelproductions.com";CAP=16*1024*1024;OUTCAP=8*1024*1024;METACAP=80000
ID=re.compile(r"[A-Za-z][A-Za-z0-9]{2,45}")
ROLES={"Color":"basecolor.jpg","NormalGL":"normal_gl.jpg","Roughness":"roughness.jpg","Displacement":"height.jpg","Metalness":"metallic.jpg","AmbientOcclusion":"ao.jpg","Opacity":"opacity.jpg"}
REQUIRED={"basecolor.jpg","normal_gl.jpg","roughness.jpg"}
def request(text):
 m=re.fullmatch(r"(?iu)(?:pobierz|sprowadź|sprowadz|zaimportuj)\s+(?:materiał|material|tekstury PBR)\s+ambientCG\s+([A-Za-z][A-Za-z0-9]{2,45})[?!]?",text.strip())
 return m[1] if m else None
def provider_path(url,asset,stage):
 p=urllib.parse.urlsplit(url)
 if p.scheme!="https" or p.username or p.password or p.port is not None or p.fragment or p.netloc!=p.hostname:raise ValueError(BAD)
 if stage=="meta":
  want="/api/v2/full_json?id="+asset+"&include=downloadData"
  if p.hostname!=HOST or p.path+"?"+p.query!=want:raise ValueError(BAD)
 elif p.hostname==HOST:
  if p.path!="/get" or p.query!="file="+asset+"_1K-JPG.zip":raise ValueError(BAD)
 elif p.hostname==CDN:
  if p.query or not re.fullmatch(r"/file/ambientCG-Web/download/"+re.escape(asset)+r"_[A-Za-z0-9_-]{1,100}/"+re.escape(asset)+r"_1K-JPG\.zip",p.path):raise ValueError(BAD)
 else:raise ValueError(BAD)
 return p.hostname,p.path+("?" + p.query if p.query else "")
def fetch(url,asset,stage,cap):
 deadline=time.monotonic()+70
 for _ in range(3):
  host,path=provider_path(url,asset,stage);check_cooldown(host)
  remaining=deadline-time.monotonic()
  if remaining<=0:raise ValueError(BAD)
  conn=PinnedHTTPS(host,pinned_ip(host),min(20,remaining))
  try:
   conn.request("GET",path,headers={"User-Agent":"BobAI/0.66 ambientCG material import","Accept":"application/json" if stage=="meta" else "application/zip,application/octet-stream","Accept-Encoding":"identity","Connection":"close"})
   r=conn.getresponse()
   if r.status in (301,302,303,307,308) and stage=="zip":
    loc=r.getheader("Location")
    if not loc:raise ValueError(BAD)
    url=urllib.parse.urljoin(url,loc);continue
   if r.status==429:record_rate_limit(host,r.getheader("Retry-After"))
   if r.status!=200 or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError(BAD)
   mime=r.getheader("Content-Type","").split(";")[0].lower()
   if mime not in (("application/json",) if stage=="meta" else ("application/zip","application/x-zip-compressed","application/octet-stream")):raise ValueError(BAD)
   return read_body(r,cap,deadline)
  finally:conn.close()
 raise ValueError(BAD)
def metadata(raw,requested):
 def unique(pairs):
  d={}
  for k,v in pairs:
   if k in d:raise ValueError(BAD)
   d[k]=v
  return d
 if len(raw)>METACAP:raise ValueError(BAD)
 rows=json.loads(raw,object_pairs_hook=unique)["foundAssets"]
 if not isinstance(rows,list) or len(rows)!=1:raise ValueError(BAD)
 a=rows[0];asset=a["assetId"]
 if not ID.fullmatch(asset) or asset.lower()!=requested.lower() or a.get("dataType")!="Material":raise ValueError(BAD)
 links=a["downloadFolders"]["default"]["downloadFiletypeCategories"]["zip"]["downloads"]
 matches=[d for d in links if d.get("attribute")=="1K-JPG" and d.get("fileName")==asset+"_1K-JPG.zip"]
 if len(matches)!=1:raise ValueError(BAD)
 d=matches[0];size=d.get("size");url=d.get("downloadLink")
 if type(size) is not int or not 1<=size<=CAP or url!="https://"+HOST+"/get?file="+asset+"_1K-JPG.zip":raise ValueError(BAD)
 method=a.get("creationMethod")
 if not isinstance(method,str) or not re.fullmatch("[A-Za-z0-9_]{1,40}",method):method="unknown"
 return asset,method,size,url
def convert(raw,asset,method,expected):
 if len(raw)!=expected or len(raw)>CAP:raise ValueError(BAD)
 out={};preview=None;total=0;dimensions=None
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  entries=z.infolist()
  if not 3<=len(entries)<=64:raise ValueError(BAD)
  seen=set()
  for f in entries:
   name=f.filename
   if name in seen or f.is_dir() or not re.fullmatch(r"[A-Za-z0-9_.-]{1,150}",name) or name in (".","..") or (f.external_attr>>16)&0o170000 not in (0,stat.S_IFREG) or f.flag_bits&1:raise ValueError(BAD)
   seen.add(name)
   match=re.fullmatch(re.escape(asset)+r"_1K-JPG_([A-Za-z]+)\.jpg",name)
   role=ROLES.get(match[1]) if match else None
   if role is None and name!=asset+".png":continue
   if not 16<=f.file_size<=OUTCAP or total+f.file_size>OUTCAP:raise ValueError(BAD)
   data=z.read(f);total+=len(data)
   if role:
    if role in out or not data.endswith(b"\xff\xd9"):raise ValueError(BAD)
    w,h,precision,c,_,ori=inspect_stream(io.BytesIO(data))
    if max(w,h)!=1024 or min(w,h)<16 or precision!=8 or c not in (1,3) or ori not in (None,1):raise ValueError(BAD)
    if dimensions is not None and dimensions!=(w,h):raise ValueError(BAD)
    dimensions=(w,h)
    out[role]=data
   else:
    w,h,c,*_=decode(data)
    if not 1<=w<=1024 or not 1<=h<=1024:raise ValueError(BAD)
    preview=data
 if not REQUIRED<=out.keys() or preview is None:raise ValueError(BAD)
 report={"provider":"ambientCG","asset":asset,"source":"https://ambientcg.com/a/"+asset,"license":"CC0","license_url":"https://docs.ambientcg.com/license/","creation_method":method,"variant":"1K-JPG","dimensions_px":dimensions,"source_zip_sha256":hashlib.sha256(raw).hexdigest(),"maps":[{"name":k,"sha256":hashlib.sha256(v).hexdigest(),"width":dimensions[0],"height":dimensions[1]} for k,v in sorted(out.items())],"notes":"Provider's original JPG map bytes, 8-bit JPEG headers + ZIP CRC checked; NormalGL selected (not NormalDX). Preview from provider. No .blend/.tres/.usdc/.mtlx or other bundled scene files. No claim image generation or measured material realism."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  for k,v in sorted(out.items()):z.writestr(k,v)
  z.writestr("preview.png",preview);z.writestr("report.json",json.dumps(report,ensure_ascii=False))
 if len(b.getvalue())>OUTCAP:raise ValueError(BAD)
 return b.getvalue(),preview,report
def run(asset,transport=fetch):
 if not ID.fullmatch(asset):raise ValueError(BAD)
 raw=transport("https://"+HOST+"/api/v2/full_json?id="+asset+"&include=downloadData",asset,"meta",METACAP)
 canonical,method,size,url=metadata(raw,asset);download=transport(url,canonical,"zip",CAP)
 return convert(download,canonical,method,size)
def answer(r):return f"Pobrałem materiał {r['asset']} z ambientCG (CC0), {r['dimensions_px'][0]} × {r['dimensions_px'][1]}, {len(r['maps'])} map PBR. ZIP zawiera oryginalne mapy JPG, w tym kolor, NormalGL i roughness, oraz podgląd od dostawcy. Bez plików scen. To gotowy rzeczywisty materiał, nie obraz wygenerowany przez Boba. Źródło: {r['source']}"
def handle(chat,asset):
 try:
  archive,png,r=run(asset);return chat.result(answer(r),anchor={"kind":"local_chat_history"},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(archive).decode())
 except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError,UnicodeError,zipfile.BadZipFile,zlib.error,struct.error,RecursionError):return chat.result(BAD)
