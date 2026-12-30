"""Bounded exact alpha analysis for 8-bit noninterlaced PNG; no image modification."""
import re,zlib,struct
from png_info052 import header
from material_photo import _paeth
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:przezroczystość|przezroczystosc|kanał\s+alfa|kanal\s+alfa)\s+(?:obrazu|tekstury|png)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?",text.strip())
 return m[1] if m else None
def decode(raw):
 if not 33<=len(raw)<=8*1024*1024:raise ValueError("limit")
 w,h,bit,color=header(raw[:33]);channels={0:1,2:3,4:2,6:4}.get(color)
 if not channels or bit!=8 or raw[28]!=0 or w*h>1024*1024:raise ValueError("unsupported")
 pos=8;blocks=[];closed=False;ended=False
 while pos+12<=len(raw):
  n=struct.unpack_from(">I",raw,pos)[0];kind=raw[pos+4:pos+8];start=pos+8;stop=start+n
  if stop+4>len(raw):raise ValueError("truncated")
  data=raw[start:stop]
  if zlib.crc32(kind+data)&0xffffffff!=struct.unpack_from(">I",raw,stop)[0]:raise ValueError("crc")
  if kind in (b"tRNS",b"acTL",b"fcTL",b"fdAT"):raise ValueError("unsupported")
  if kind==b"IHDR":
   if pos!=8 or n!=13:raise ValueError("header")
  elif kind==b"IDAT":
   if closed:raise ValueError("IDAT")
   blocks.append(data)
  elif kind==b"IEND":
   if n!=0:raise ValueError("IEND")
   ended=True;pos=stop+4;break
  elif kind[:1].isupper() and kind!=b"PLTE":raise ValueError("critical")
  if blocks and kind!=b"IDAT":closed=True
  pos=stop+4
 if not ended or pos!=len(raw) or not blocks:raise ValueError("incomplete")
 stride=w*channels;expected=(stride+1)*h;stream=zlib.decompressobj();scan=stream.decompress(b"".join(blocks),expected+1)
 if len(scan)!=expected or not stream.eof or stream.unconsumed_tail or stream.unused_data:raise ValueError("inflate")
 prev=bytearray(stride);pixels=bytearray(w*h*channels);zero=partial=opaque=0;minx=w;miny=h;maxx=maxy=-1
 for y in range(h):
  f=scan[y*(stride+1)];line=bytearray(scan[y*(stride+1)+1:(y+1)*(stride+1)])
  if f>4:raise ValueError("filter")
  if f:
   for i in range(stride):
    a=line[i-channels] if i>=channels else 0;b=prev[i];c=prev[i-channels] if i>=channels else 0
    line[i]=(line[i]+(a if f==1 else b if f==2 else (a+b)//2 if f==3 else _paeth(a,b,c)))&255
  prev=line;pixels[y*stride:(y+1)*stride]=line
  for x in range(w):
   alpha=line[x*channels+channels-1] if channels in (2,4) else 255
   if alpha==0:zero+=1
   else:
    if alpha==255:opaque+=1
    else:partial+=1
    minx=min(x,minx);maxx=max(x,maxx);miny=min(y,miny);maxy=max(y,maxy)
 return w,h,channels,bytes(pixels),(minx,miny,maxx,maxy),(zero,partial,opaque)
def report(raw):
 w,h,channels,pixels,box,counts=decode(raw)
 minx,miny,maxx,maxy=box;zero,partial,opaque=counts
 bbox=f"x {minx}–{maxx}, y {miny}–{maxy}" if maxx>=0 else "brak widocznych pikseli"
 return f"PNG {w} × {h}: całkowicie przezroczyste {zero}, częściowo przezroczyste {partial}, nieprzezroczyste {opaque} (z {w*h}).\nObszar alfa > 0: {bbox}. Współrzędne od zera, lewy górny róg.\nDokładna analiza kanału alfa obsługiwanego PNG; bez przerabiania obrazu."
def run(w,path):
 p=safe_path(w.root,path,{".png"})
 with p.open("rb") as f:return report(f.read(8*1024*1024+1))
