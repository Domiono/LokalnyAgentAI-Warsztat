"""Estimate uneven multiplicative lighting on one homogeneous opaque texture.
Only relative correction; real albedo cannot be recovered from one photograph.
"""
import base64,math,re,zlib,struct
from png_alpha056 import decode
from material_jobs import png_bytes
from program_adapters import safe_path
from natural_chat import fold
BAD="Nie przygotowałem kopii. Wybierz jedno nieprzezroczyste zdjęcie tekstury PNG, 64–1024 px na bok. Potrzebuję materiału o podobnym kolorze na całym zdjęciu. Nie odtwarzam utraconych szczegółów ani prawdziwego albedo."
G=8
# Only an explicitly requested lighting correction of a named texture/photo.
P=re.compile(r"(?iu)\s*(?:wyrównaj|wyrownaj|usuń|usun|zmniejsz|popraw)\s+(?:(?:nierówne|nierowne|wypalone|nierównomierne|nierownomierne)\s+)?(?:oświetlenie|oswietlenie|światło|swiatlo|cienie)\s+(?:z|na|w)\s+(?:(?:zdjęciu|zdjeciu|zdjęcia|zdjecia)\s+)?(?:tekstury\s+)?(?:pliku\s+)?([A-Za-z0-9_./-]{1,160}\.png)[.!?]?\s*")
def request(text):
 m=P.fullmatch(text);return m[1] if m else None
LUT=[(v/255)/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4 for v in range(256)]
def encode(v):
 v=max(0,min(1,v));return max(0,min(255,math.floor(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)+.5)))
def grid(w,h,c,p):
 sums=[0.]*(G*G);counts=[0]*(G*G);dark=0
 for y in range(h):
  gy=y*G//h
  for x in range(w):
   i=(y*w+x)*c
   lum=LUT[p[i]] if c==1 else .2126*LUT[p[i]]+.7152*LUT[p[i+1]]+.0722*LUT[p[i+2]]
   if lum<.004:dark+=1
   j=gy*G+x*G//w;sums[j]+=math.log(max(.004,lum));counts[j]+=1
 if dark>w*h*.1:raise ValueError(BAD)
 return [v/n for v,n in zip(sums,counts)]
def spread(a):return max(a)-min(a)
def center(g,n):
 lo=(g*n+G-1)//G;hi=((g+1)*n+G-1)//G
 return (lo+hi-1)/2
def interp_axis(v,n):
 centers=[center(i,n) for i in range(G)]
 i=next((i for i in range(G-1) if v<=centers[i+1]),G-2)
 return i,(v-centers[i])/(centers[i+1]-centers[i])
def convert(raw):
 w,h,c,p,_,alpha=decode(raw)
 if c not in (1,3,4) or alpha[0] or alpha[1] or not (64<=w<=1024 and 64<=h<=1024):raise ValueError(BAD)
 initial=grid(w,h,c,p);ordered=sorted(initial);ref=(ordered[31]+ordered[32])/2
 # Large discontinuities or strong dynamic range are ambiguous; this is a
 # low-frequency estimate rather than removing hard cast shadows or highlights.
 if spread(initial)<.12 or spread(initial)>1.65 or any(abs(initial[y*G+x]-initial[y*G+x+1])>.55 for y in range(G) for x in range(G-1)) or any(abs(initial[y*G+x]-initial[(y+1)*G+x])>.55 for y in range(G-1) for x in range(G)):raise ValueError(BAD)
 xs=[interp_axis(x,w) for x in range(w)];ys=[interp_axis(y,h) for y in range(h)]
 out=bytearray(p);clipped=0
 for y,(a,v) in enumerate(ys):
  for x,(b,u) in enumerate(xs):
   field=(initial[a*G+b]*(1-u)+initial[a*G+b+1]*u)*(1-v)+(initial[(a+1)*G+b]*(1-u)+initial[(a+1)*G+b+1]*u)*v
   gain=max(.5,min(2.,math.exp(ref-field)));i=(y*w+x)*c;channels=1 if c==1 else 3;mx=max(LUT[p[i+k]] for k in range(channels))
   if gain*mx>1:clipped+=1;gain=min(gain,1/mx)
   for k in range(channels):out[i+k]=encode(LUT[p[i+k]]*gain)
 if clipped>w*h*.02:raise ValueError(BAD)
 after=grid(w,h,c,out)
 if spread(after)>spread(initial)*.8:raise ValueError(BAD)
 if c==4:
  def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
  data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+out[y*w*c:(y+1)*w*c] for y in range(h)),6))+chunk(b"IEND",b"")
 else:data=png_bytes(w,h,out,c)
 check=decode(data)
 if check[:3]!=(w,h,c) or check[3]!=out:raise ValueError(BAD)
 return data,w,h,spread(initial),spread(after)
def answer(w,h,b,a):return f"Wyrównałem nierówne oświetlenie w kopii PNG {w} × {h}. Różnica jasności dużych obszarów (logarytmiczna) spadła o {100*(1-a/b):.0f}%. Zachowałem rozmiar i w przybliżeniu proporcje barw; oryginał bez zmian. To szacunkowa korekta cieni na podobnym materiale, nie odzysk prawdziwego albedo ani nowych szczegółów; duże rzeczywiste różnice barwy mogą osłabnąć. Nie stosuj do map normalnych."
def handle(chat,path):
 try:
  f=safe_path(chat.s.w.root,path,{".png"})
  with f.open("rb") as stream:raw=stream.read(8*1024*1024+1)
  data,w,h,b,a=convert(raw);return chat.result(answer(w,h,b,a),anchor={"kind":"resized_png"},photo_image=base64.b64encode(data).decode())
 except (OSError,ValueError,TypeError,zlib.error):return chat.result(BAD)
