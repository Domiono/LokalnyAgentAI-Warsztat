"""Bounded deterministic patch-based synthesis of a larger periodic RGB texture."""
import base64,hashlib,io,json,re,zipfile,zlib,struct
from png_alpha056 import decode
from material_jobs import png_bytes
from program_adapters import safe_path
BAD="Nie utworzyłem większej tekstury. Wymagam nieprzezroczystej próbki PNG RGB/RGBA 8-bit 64–256 px na bok i większego rozmiaru 128, 256 lub 512 px. Oryginał bez zmian."
P=48;STEP=32;CAND=12
def request(text):
 m=re.fullmatch(r"(?iu)(?:utwórz|utworz|zbuduj|wygeneruj)\s+wi[ęe]ksz[ąa]\s+tekstur[ęe]\s+z\s+pr[óo]bki\s+PNG\s+([A-Za-z0-9_./-]{1,160}\.png)\s+rozmiar\s+(128|256|512)\s*px[?!]?",text.strip())
 return (m[1],int(m[2])) if m else None
def build(raw,N):
 w,h,ch,data,_,counts=decode(raw)
 if ch not in (3,4) or counts[2]!=w*h or not (64<=w<=256 and 64<=h<=256 and N in (128,256,512) and N>max(w,h)):raise ValueError(BAD)
 src=bytes(data[i*ch+j] for i in range(w*h) for j in range(3));out=bytearray(N*N*3);filled=bytearray(N*N);direct=bytearray(N*N);seed=int.from_bytes(hashlib.sha256(src).digest()[:4],"big");state=seed
 def rnd(n):
  nonlocal state
  state=(1664525*state+1013904223)&0xffffffff
  return ((state>>8)*n)>>24
 offsets=[]
 for oy in range(0,N,STEP):
  for ox in range(0,N,STEP):
   best=None
   for _ in range(CAND):
    sx,sy=rnd(w-P+1),rnd(h-P+1);score=0
    for y in range(0,P,4):
     row=((oy+y)%N)*N;sr=((sy+y)*w+sx)*3
     for x in range(0,P,4):
      d=row+(ox+x)%N
      if filled[d]:
       j=d*3;k=sr+x*3;score+=sum((out[j+c]-src[k+c])**2 for c in range(3))
    if best is None or score<best[0]:best=(score,sx,sy)
   _,sx,sy=best;offsets.append([sx,sy])
   for y in range(P):
    row=((oy+y)%N)*N;sr=((sy+y)*w+sx)*3
    for x in range(P):
     d=row+(ox+x)%N;j=d*3;k=sr+x*3
     # Blend only overlapping pixels near patch boundaries. Interior remains copied.
     if not filled[d]:out[j:j+3]=src[k:k+3];filled[d]=1;direct[d]=1
     else:
      a=min(16,x+1,y+1,P-x,P-y);direct[d]=int(a==16)
      for c in range(3):out[j+c]=(out[j+c]*(16-a)+src[k+c]*a+8)//16
 if not all(filled):raise ValueError(BAD)
 # Blend a narrow 4px border to exact paired endpoints for portable repeat.
 for axis in (0,1):
  for i in range(N):
   for j in range(4):
    a=(i*N+j if axis==0 else j*N+i)*3;b=(i*N+N-1-j if axis==0 else (N-1-j)*N+i)*3
    direct[a//3]=direct[b//3]=0
    for c in range(3):
     v,u=out[a+c],out[b+c];m=(v+u+1)//2
     out[a+c]=(m*(4-j)+v*j+2)//4;out[b+c]=(m*(4-j)+u*j+2)//4
 # Actual unique source palette match count; exact border condition measured.
 palette={src[i:i+3] for i in range(0,len(src),3)}
 retained=sum(bytes(out[i:i+3]) in palette for i in range(0,len(out),3))
 seam=max(max(abs(out[(i*N)*3+c]-out[(i*N+N-1)*3+c]) for i in range(N) for c in range(3)),max(abs(out[i*3+c]-out[((N-1)*N+i)*3+c]) for i in range(N) for c in range(3)))
 if seam:raise ValueError(BAD)
 png=png_bytes(N,N,out,3);r={"source_pixels":[w,h],"target_pixels":[N,N],"seed":seed,"patch":P,"stride":STEP,"candidates":CAND,"patch_origins":offsets,"source_palette_match_count":retained,"direct_patch_texel_count":sum(direct),"opposite_edge_max_difference":seam,"source_sha256":hashlib.sha256(raw).hexdigest(),"notes":"Patch sampling with overlap error matching, weighted blends, 4px paired-edge blend. RGB only; actual source texels retained where not blended. No invented lighting/normal/roughness or guarantee invisible seams."}
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:z.writestr("basecolor.png",png);z.writestr("report.json",json.dumps(r,allow_nan=False))
 return b.getvalue(),png,r
def answer(r):return f"Utworzyłem większą teksturę z próbki {r['source_pixels'][0]} × {r['source_pixels'][1]} → {r['target_pixels'][0]} × {r['target_pixels'][1]} px, składając {len(r['patch_origins'])} wycinków dopasowanych w miejscach nakładania. Bez prostego rozciągnięcia obrazu. Przeciwległe krawędzie pikselowo zgodne; część pikseli połączono łagodnie. To mapa koloru, nie komplet PBR. Oryginał bez zmian. Pobierz ZIP."
def handle(chat,cmd):
 try:
  path=safe_path(chat.s.w.root,cmd[0],{".png"})
  with path.open("rb") as f:raw=f.read(8*1024*1024+1)
  a,png,r=build(raw,cmd[1]);return chat.result(answer(r),anchor={"kind":"project_read","project":chat.project_key()},photo_image=base64.b64encode(png).decode(),model_archive=base64.b64encode(a).decode())
 except (OSError,ValueError,TypeError,KeyError,OverflowError,zlib.error,struct.error):return chat.result(BAD)
