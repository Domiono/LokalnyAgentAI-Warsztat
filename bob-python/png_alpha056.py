"""Bounded exact alpha analysis for 8-bit noninterlaced PNG; no image modification."""
import re,zlib,struct
from png_info052 import header
from material_photo import _paeth
from program_adapters import safe_path
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:przezroczystość|przezroczystosc|kanał\s+alfa|kanal\s+alfa)\s+(?:obrazu|tekstury|png)\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)[?!]?",text.strip())
 return m[1] if m else None
def _scanlines(raw,stride,height):
 # All chunks have passed CRC/order/bounds before this second header walk.
 # zlib emits at most 64 KiB at a time; retain only a partial scanline.
 view=memoryview(raw);pending=bytearray(stride+1);used=0;total=0
 expected=(stride+1)*height;stream=zlib.decompressobj()
 def chunks():
  nonlocal total
  pos=8
  while pos+12<=len(raw):
   n=struct.unpack_from(">I",raw,pos)[0];kind=raw[pos+4:pos+8];start=pos+8;stop=start+n;pos=stop+4
   if kind==b"IEND":break
   if kind!=b"IDAT":continue
   for i in range(start,stop,65536):
    part=view[i:min(stop,i+65536)]
    while part:
     block=stream.decompress(part,min(65536,expected-total+1))
     total+=len(block)
     if total>expected or stream.unused_data:raise ValueError("inflate")
     if block:yield block
     tail=stream.unconsumed_tail
     if len(tail)==len(part) and not block:raise ValueError("inflate")
     part=tail
  while not stream.eof:
   block=stream.decompress(b"",min(65536,expected-total+1))
   if not block:break
   total+=len(block)
   if total>expected or stream.unused_data:raise ValueError("inflate")
   yield block
  if total!=expected or not stream.eof or stream.unconsumed_tail or stream.unused_data:raise ValueError("inflate")
 for block in chunks():
  b=memoryview(block);pos=0
  while pos<len(b):
   n=min(len(b)-pos,len(pending)-used);pending[used:used+n]=b[pos:pos+n];used+=n;pos+=n
   if used==len(pending):
    yield pending
    used=0
 if used:raise ValueError("inflate")
def _decode(raw,consumer,keep_pixels):
 if not 33<=len(raw)<=8*1024*1024:raise ValueError("limit")
 w,h,bit,color=header(raw[:33]);channels={0:1,2:3,4:2,6:4}.get(color)
 if not channels or bit!=8 or raw[28]!=0 or w*h>1024*1024:raise ValueError("unsupported")
 pos=8;view=memoryview(raw);idat=False;closed=False;ended=False
 while pos+12<=len(raw):
  n=struct.unpack_from(">I",raw,pos)[0];kind=raw[pos+4:pos+8];start=pos+8;stop=start+n
  if stop+4>len(raw):raise ValueError("truncated")
  data=view[start:stop]
  if zlib.crc32(data,zlib.crc32(kind))&0xffffffff!=struct.unpack_from(">I",raw,stop)[0]:raise ValueError("crc")
  if kind in (b"tRNS",b"acTL",b"fcTL",b"fdAT"):raise ValueError("unsupported")
  if kind==b"IHDR":
   if pos!=8 or n!=13:raise ValueError("header")
  elif kind==b"IDAT":
   if closed:raise ValueError("IDAT")
   idat=True
  elif kind==b"IEND":
   if n!=0:raise ValueError("IEND")
   ended=True;pos=stop+4;break
  elif kind[:1].isupper() and kind!=b"PLTE":raise ValueError("critical")
  if idat and kind!=b"IDAT":closed=True
  pos=stop+4
 if not ended or pos!=len(raw) or not idat:raise ValueError("incomplete")
 stride=w*channels
 prev=bytearray(stride);pixels=bytearray(w*h*channels) if keep_pixels else None
 has_alpha=channels in (2,4);zero=partial=0;opaque=0 if has_alpha else w*h
 minx,miny,maxx,maxy=(w,h,-1,-1) if has_alpha else (0,0,w-1,h-1)
 for y,row in enumerate(_scanlines(raw,stride,h)):
  f=row[0];line=row[1:]
  if f>4:raise ValueError("filter")
  if f:
   for i in range(stride):
    a=line[i-channels] if i>=channels else 0;b=prev[i];c=prev[i-channels] if i>=channels else 0
    line[i]=(line[i]+(a if f==1 else b if f==2 else (a+b)//2 if f==3 else _paeth(a,b,c)))&255
  prev=line
  if pixels is not None:pixels[y*stride:(y+1)*stride]=line
  if has_alpha:
   for x in range(w):
    alpha=line[x*channels+channels-1]
    if alpha==0:zero+=1
    else:
     if alpha==255:opaque+=1
     else:partial+=1
     minx=min(x,minx);maxx=max(x,maxx);miny=min(y,miny);maxy=max(y,maxy)
  # Internal analysis visitor only; read-only row during this callback.
  # The caller publishes nothing until all rows/stream end are verified.
  if consumer is not None:consumer(y,w,h,channels,line)
 return w,h,channels,bytes(pixels) if pixels is not None else None,(minx,miny,maxx,maxy),(zero,partial,opaque)
def decode(raw):
 return _decode(raw,None,True)
def scan(raw,consumer=None):
 return _decode(raw,consumer,False)
def report(raw):
 w,h,channels,pixels,box,counts=scan(raw)
 minx,miny,maxx,maxy=box;zero,partial,opaque=counts
 bbox=f"x {minx}–{maxx}, y {miny}–{maxy}" if maxx>=0 else "brak widocznych pikseli"
 return f"PNG {w} × {h}: całkowicie przezroczyste {zero}, częściowo przezroczyste {partial}, nieprzezroczyste {opaque} (z {w*h}).\nObszar alfa > 0: {bbox}. Współrzędne od zera, lewy górny róg.\nDokładna analiza kanału alfa obsługiwanego PNG; bez przerabiania obrazu."
def run(w,path):
 p=safe_path(w.root,path,{".png"})
 with p.open("rb") as f:return report(f.read(8*1024*1024+1))
