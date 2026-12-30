"""JPEG marker inspection up to SOS; EXIF orientation only, no full decoding."""
import re,struct
from program_adapters import safe_path
LIMIT=1024*1024
SOFS={0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF}
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:rozmiar|wymiary|metadane|orientację|orientacje)\s+(?:zdjęcia|zdjecia|jpeg|jpg)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.(?:jpg|jpeg))[?!]?",text.strip())
 return m[1] if m else None
def orientation(data):
 if not data.startswith(b"Exif\0\0"):return None
 t=data[6:]
 if len(t)<8 or t[:2] not in (b"II",b"MM"):return None
 order="<" if t[:2]==b"II" else ">"
 try:
  if struct.unpack_from(order+"H",t,2)[0]!=42:return None
  pos=struct.unpack_from(order+"I",t,4)[0]
  if pos<8 or pos+2>len(t):return None
  n=struct.unpack_from(order+"H",t,pos)[0];pos+=2
  if n>256 or pos+12*n>len(t):return None
  vals=[]
  for i in range(n):
   tag,kind,count=struct.unpack_from(order+"HHI",t,pos+12*i)
   if tag==274:
    if kind!=3 or count!=1:return None
    vals.append(struct.unpack_from(order+"H",t,pos+12*i+8)[0])
  return vals[0] if len(vals)==1 and 1<=vals[0]<=8 else None
 except struct.error:return None
def inspect_stream(f):
 total=0
 def read(n):
  nonlocal total
  if total+n>LIMIT:raise ValueError("limit")
  data=f.read(n);total+=len(data)
  if len(data)!=n:raise ValueError("truncated")
  return data
 if read(2)!=b"\xff\xd8":raise ValueError("signature")
 geometry=None;orientations=[]
 for _ in range(128):
  if read(1)!=b"\xff":raise ValueError("marker")
  marker=read(1)[0]
  while marker==255:marker=read(1)[0]
  if marker in (0,0xd8,0xd9,0x01) or 0xd0<=marker<=0xd7:raise ValueError("unexpected marker")
  length=struct.unpack(">H",read(2))[0]
  if length<2:raise ValueError("length")
  seg=read(length-2)
  if marker==0xda:
   if not geometry or len(seg)<6:raise ValueError("missing SOF/SOS")
   w,h,precision,components,sof=geometry
   ori=orientations[0] if len(orientations)==1 else None
   return w,h,precision,components,sof,ori
  if marker in SOFS:
   if geometry or len(seg)<6:raise ValueError("SOF")
   precision,h,w,components=struct.unpack(">BHHB",seg[:6])
   if not w or not h or not 1<=components<=4 or len(seg)!=6+components*3 or not 8<=precision<=16:raise ValueError("dimensions")
   geometry=w,h,precision,components,marker
  if marker==0xe1 and seg.startswith(b"Exif\0\0"):orientations.append(orientation(seg))
 raise ValueError("segment limit")
def report(stream):
 w,h,p,c,marker,ori=inspect_stream(stream);mode="bazowy" if marker==0xc0 else "progresywny" if marker==0xc2 else "inny SOF"
 rotated=ori in (5,6,7,8)
 return f"JPEG: {w} × {h} pikseli; {p} bit; kanały/składowe {c}; tryb {mode}.\nOrientacja EXIF: "+(str(ori) if ori else "niepotwierdzona")+(f" (po zastosowaniu orientacji {h} × {w})" if rotated else "")+f". Szacunek RGBA8: {w*h*4/1048576:.2f} MiB.\nTylko nagłówki przed danymi obrazu; bez dekodowania, weryfikacji całego JPEG i bez odczytu innych danych EXIF."
def run(w,path):
 p=safe_path(w.root,path,{".jpg",".jpeg"})
 with p.open("rb") as f:return report(f)
