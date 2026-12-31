"""Bounded local edge-preserving denoising of an existing opaque PNG photo."""
import base64,math,re,struct,zlib
from png_alpha056 import decode
from material_jobs import png_bytes
from program_adapters import safe_path
BAD="Nie przygotowałem kopii. Wybierz jedno nieprzezroczyste zdjęcie PNG RGB/RGBA lub szarości, 64–1024 px na bok. Potrzebuję zauważalnego drobnego szumu; nie zamieniam dużych różnic obrazu na domniemany szum."
P=re.compile(r"(?iu)(?:odszum|odszumij|usuń szum z|usun szum z|zmniejsz szum (?:na|w)|zredukuj szum (?:na|w))\s+(?:(?:zdjęcie|zdjecie|zdjęcia|zdjecia|zdjęciu|zdjeciu|obraz|obrazu|obrazie|tekstury|teksturę|teksture|teksturze)\s+)?(?:w\s+pliku\s+|z\s+pliku\s+|pliku\s+)?([A-Za-z0-9_./-]{1,160}\.png)[.!?]?")
def request(text):
 m=P.fullmatch(text.strip());return m[1] if m else None
def estimate(w,h,ch,p):
 # Robust lower quartile of tile-wise medians of horizontal/vertical
 # 2nd differences; linear/slow texture slopes cancel. No full-size floats.
 C=1 if ch==1 else 3;medians=[]
 for y0 in range(0,h,32):
  for x0 in range(0,w,32):
   vals=[]
   for y in range(max(y0,1),min(y0+32,h-1),3):
    for x in range(max(x0,1),min(x0+32,w-1),3):
     i=(y*w+x)*ch
     for c in range(C):
      vals.append(abs(p[i-ch+c]-2*p[i+c]+p[i+ch+c]))
      vals.append(abs(p[i-w*ch+c]-2*p[i+c]+p[i+w*ch+c]))
   if len(vals)>=12:vals.sort();medians.append(vals[len(vals)//2])
 if len(medians)<4:raise ValueError(BAD)
 medians.sort();return medians[len(medians)//4]/1.652
def encode(w,h,ch,p):
 if ch in (1,3):return png_bytes(w,h,p,ch)
 def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+p[y*w*ch:(y+1)*w*ch] for y in range(h)),6))+chunk(b"IEND",b"")
def denoise(raw):
 w,h,ch,p,_,alpha=decode(raw)
 if ch not in (1,3,4) or alpha[0] or alpha[1] or not (64<=w<=1024 and 64<=h<=1024):raise ValueError(BAD)
 sigma=estimate(w,h,ch,p)
 if not 2.<=sigma<=35.:raise ValueError(BAD)
 # Range weight uses RGB mean absolute difference and fixed spatial weights.
 # Two separable passes use original guide pixels, not a repeatedly blurred guide.
 range_w=[math.floor(256*math.exp(-.5*(i/(2.2*sigma))**2)+.5) for i in range(256)]
 C=1 if ch==1 else 3;spatial=(1,2,1)
 def run(src,vertical):
  out=bytearray(src)
  for y in range(h):
   for x in range(w):
    i=(y*w+x)*ch
    accum=[0,0,0];total=0
    for j,k in enumerate(range(-1,2)):
     q=(max(0,min(h-1,y+k))*w+x)*ch if vertical else (y*w+max(0,min(w-1,x+k)))*ch
     if C==1:diff=abs(p[i]-p[q])
     else:diff=(abs(p[i]-p[q])+abs(p[i+1]-p[q+1])+abs(p[i+2]-p[q+2])+1)//3
     weight=spatial[j]*range_w[diff];total+=weight
     for c in range(C):accum[c]+=src[q+c]*weight
    for c in range(C):out[i+c]=(accum[c]+total//2)//total
  return out
 result=run(run(p,False),True);after=estimate(w,h,ch,result)
 # Require measured lower local residual, not exaggerated claim of recovered details.
 if after>sigma*.85 or abs(sum(result)-sum(p))/len(p)>1.5:raise ValueError(BAD)
 image=encode(w,h,ch,result);check=decode(image)
 if check[:3]!=(w,h,ch) or check[3]!=result:raise ValueError(BAD)
 return image,w,h,sigma,after
def answer(w,h,b,a):return f"Odszumiłem kopię zdjęcia PNG {w} × {h}, korzystając z lokalnego filtra zachowującego mocniejsze krawędzie. Szacunkowy drobny szum spadł o {100*(1-a/b):.0f}%. Zachowano rozmiar i oryginał. To ograniczona korekta szumu, nie odtwarzanie utraconych szczegółów; drobna faktura też może osłabnąć."
def handle(chat,path):
 try:
  f=safe_path(chat.s.w.root,path,{".png"})
  with f.open("rb") as stream:raw=stream.read(8*1024*1024+1)
  data,w,h,b,a=denoise(raw);return chat.result(answer(w,h,b,a),anchor={"kind":"resized_png"},photo_image=base64.b64encode(data).decode())
 except (OSError,ValueError,TypeError,zlib.error):return chat.result(BAD)
