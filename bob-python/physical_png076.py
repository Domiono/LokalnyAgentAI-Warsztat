"""RECREATED pure physical-canvas fit. No chat, picker, or publication authority."""
import math,struct,zlib
from png_alpha056 import decode
SIG=b"\x89PNG\r\n\x1a\n";LIMIT=1024*1024;MAX_BYTES=6*1024*1024
def chunks(raw):
 if not isinstance(raw,bytes) or not 33<=len(raw)<=MAX_BYTES or raw[:8]!=SIG:raise ValueError("PNG bound")
 pos=8;rows=[]
 while pos+12<=len(raw):
  n=struct.unpack_from(">I",raw,pos)[0];k=raw[pos+4:pos+8];end=pos+12+n
  if end>len(raw):raise ValueError("PNG truncated")
  d=raw[pos+8:end-4]
  if zlib.crc32(k+d)&0xffffffff!=struct.unpack_from(">I",raw,end-4)[0]:raise ValueError("CRC")
  rows.append((k,d));pos=end
  if k==b"IEND":break
 if pos!=len(raw) or not rows or rows[0][0]!=b"IHDR" or rows[-1]!=(b"IEND",b""):raise ValueError("PNG order")
 return rows
def profile(raw):
 seen=set();out=[];body=False;ended=False
 for i,(k,d) in enumerate(chunks(raw)):
  if k==b"IHDR":
   if i!=0 or len(d)!=13:raise ValueError("IHDR")
  elif k==b"IDAT":
   if ended:raise ValueError("IDAT")
   body=True
  elif k==b"IEND":
   if not body:raise ValueError("IDAT")
  else:
   if body:ended=True
   if k in seen or body:raise ValueError("metadata order")
   seen.add(k)
   if k==b"pHYs":
    if len(d)!=9 or d[-1] not in (0,1):raise ValueError("pHYs")
    x,y=struct.unpack(">II",d[:8])
    if not x or not y:raise ValueError("pHYs")
   elif k==b"sRGB":
    if len(d)!=1 or d[0]>3:raise ValueError("sRGB")
    out.append((k,d))
   elif k==b"gAMA":
    if len(d)!=4 or not struct.unpack(">I",d)[0]:raise ValueError("gAMA")
    out.append((k,d))
   elif k==b"cHRM":
    if len(d)!=32 or any(v>100000 for v in struct.unpack(">8I",d)):raise ValueError("cHRM")
    out.append((k,d))
   else:raise ValueError("unknown metadata")
 return out
def layout(w,h,mw,mh):
 if type(mw) is not int or type(mh) is not int or not 1<=mw<=1000 or not 1<=mh<=1000:raise ValueError("mm")
 q=math.lcm(1000//math.gcd(1000,mw),1000//math.gcd(1000,mh))
 need=max((1000*w+mw-1)//mw,(1000*h+mh-1)//mh)
 ppm=((need+q-1)//q)*q;tw=mw*ppm//1000;th=mh*ppm//1000
 if tw<w or th<h or tw*th>LIMIT or max(tw,th)>4096 or ppm>1000000:raise ValueError("canvas bound")
 l=(tw-w)//2;t=(th-h)//2
 return tw,th,ppm,(l,t,tw-w-l,th-h-t)
def chunk(k,d):return struct.pack(">I",len(d))+k+d+struct.pack(">I",zlib.crc32(k+d)&0xffffffff)
def fit(raw,mw,mh):
 color=profile(raw);w,h,ch,pix,_,_=decode(raw)
 if ch not in (3,4):raise ValueError("RGB/RGBA only")
 tw,th,ppm,pad=layout(w,h,mw,mh);l,t,r,b=pad;out=bytearray(tw*th*4)
 for y in range(h):
  dest=((y+t)*tw+l)*4
  if ch==4:out[dest:dest+w*4]=pix[y*w*4:(y+1)*w*4]
  else:
   for x in range(w):
    src=(y*w+x)*3;i=dest+x*4;out[i:i+4]=pix[src:src+3]+b"\xff"
 ih=struct.pack(">IIBBBBB",tw,th,8,6,0,0,0)
 packed=zlib.compress(b"".join(b"\0"+out[y*tw*4:(y+1)*tw*4] for y in range(th)),6)
 data=SIG+chunk(b"IHDR",ih)+b"".join(chunk(k,d) for k,d in color)+chunk(b"pHYs",struct.pack(">IIB",ppm,ppm,1))+chunk(b"IDAT",packed)+chunk(b"IEND",b"")
 if len(data)>MAX_BYTES or decode(data)[:4]!=(tw,th,4,bytes(out)):raise ValueError("unverified result")
 return data,{"source_px":[w,h],"output_px":[tw,th],"intent_mm":[mw,mh],"ppm":ppm,"padding":list(pad)}
