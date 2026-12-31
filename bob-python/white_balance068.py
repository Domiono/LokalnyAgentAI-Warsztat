"""White balance from an explicitly identified neutral sample, not auto-inferred scene color."""
import re,math,base64,zlib,struct
from png_alpha056 import decode
from texture_light068 import LUT,encode
from program_adapters import safe_path
BAD="Nie przygotowałem kopii. Wskaż matowy neutralny (szary lub biały) fragment bez prześwietleń, np. Popraw balans bieli w zdjęciu foto.png według neutralnego obszaru x 20 y 30 szerokość 40 wysokość 40. Współrzędne od zera, lewy górny róg. Obsługuję kolorowy, nieprzezroczysty PNG do 1024 px na bok."
P=re.compile(r"(?iu)\s*(?:popraw|ustaw|skoryguj|wyrównaj|wyrownaj)\s+balans bieli\s+(?:w|na)\s+(?:(?:zdjęciu|zdjeciu|teksturze|pliku)\s+)?([A-Za-z0-9_./-]{1,160}\.png)\s+(?:według|wedlug|na podstawie)\s+(?:neutralnego|szarego|białego|bialego)\s+obszaru\s+x\s*(\d{1,4})\s+y\s*(\d{1,4})\s+(?:szerokość|szerokosc)\s*(\d{1,4})\s+(?:wysokość|wysokosc)\s*(\d{1,4})[.!?]?\s*")
ASK=re.compile(r"(?iu)\s*(?:popraw|ustaw|skoryguj|wyrównaj|wyrownaj)\s+balans bieli\s+(?:w|na)\s+(?:(?:zdjęciu|zdjeciu|teksturze|pliku)\s+)?([A-Za-z0-9_./-]{1,160}\.png)[.!?]?\s*")
def request(text):
 m=P.fullmatch(text)
 if m:return (m[1],*(int(m[j]) for j in range(2,6)))
 m=ASK.fullmatch(text)
 return (m[1],0,0,0,0) if m else None
W=(.2126,.7152,.0722)
def lum(a):return sum(x*y for x,y in zip(W,a))
def sample(w,h,c,p,box):
 x,y,b,d=box
 if not(8<=b<=w-x and 8<=d<=h-y and x>=0 and y>=0):raise ValueError(BAD)
 sums=[0.]*3;lo=[float("inf")]*3;hi=[0.]*3
 for yy in range(y,y+d):
  for xx in range(x,x+b):
   i=(yy*w+xx)*c;s=[LUT[v] for v in p[i:i+3]];l=lum(s)
   if min(s)<.025 or max(s)>.90:raise ValueError(BAD)
   for k in range(3):
    sums[k]+=s[k];ratio=s[k]/l;lo[k]=min(lo[k],ratio);hi[k]=max(hi[k],ratio)
 if any(z-a>.12 for a,z in zip(lo,hi)):raise ValueError(BAD)
 return [v/(b*d) for v in sums]
def spread(a):return (max(a)-min(a))/lum(a)
def convert(raw,box):
 w,h,c,p,_,alpha=decode(raw)
 if c not in (3,4) or alpha[0] or alpha[1] or not (32<=w<=1024 and 32<=h<=1024):raise ValueError(BAD)
 a=sample(w,h,c,p,box);level=lum(a);gains=[level/v for v in a];before=spread(a)
 if before<.08 or min(gains)<.55 or max(gains)>1.8:raise ValueError(BAD)
 out=bytearray(p);clipped=0
 for i in range(0,len(p),c):
  s=[LUT[p[i+k]]*gains[k] for k in range(3)];mx=max(s)
  if mx>1:clipped+=1;s=[v/mx for v in s]
  for k in range(3):out[i+k]=encode(s[k])
 if clipped>w*h*.02:raise ValueError(BAD)
 after=spread(sample(w,h,c,out,box))
 if after>min(.03,before*.15):raise ValueError(BAD)
 def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
 data=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2 if c==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+out[y*w*c:(y+1)*w*c] for y in range(h)),6))+chunk(b"IEND",b"")
 if decode(data)[:4]!=(w,h,c,out):raise ValueError(BAD)
 return data,w,h,before,after
def answer(w,h,b,a):return f"Skorygowałem balans bieli w kopii PNG {w} × {h}. Odchylenie barwy wskazanego neutralnego obszaru spadło o {100*(1-a/b):.0f}%. Oryginał bez zmian. Zakładam neutralność wskazanego fragmentu i jednolitą barwę oświetlenia (sRGB); to korekta szacunkowa, nie odzysk utraconych kolorów ani kolorów w prześwietleniach."
def handle(chat,cmd):
 try:
  path,*box=cmd;f=safe_path(chat.s.w.root,path,{".png"})
  with f.open("rb") as stream:raw=stream.read(8*1024*1024+1)
  data,w,h,b,a=convert(raw,box);return chat.result(answer(w,h,b,a),anchor={"kind":"resized_png"},photo_image=base64.b64encode(data).decode())
 except (OSError,ValueError,TypeError,zlib.error):return chat.result(BAD)
