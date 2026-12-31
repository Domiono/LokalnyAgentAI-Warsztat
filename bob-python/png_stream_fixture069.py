"""Public synthetic PNG fixtures with independent full expected pixels and alpha."""
import hashlib,random,struct,zlib
from material_photo import _paeth
FMT={1:0,2:4,3:2,4:6}
def chunk(t,data):return struct.pack(">I",len(data))+t+data+struct.pack(">I",zlib.crc32(t+data))
def encoded(w,h,ch,f,seed=69,split=0,zeros=False):
 p=random.Random(seed).randbytes(w*h*ch);scan=bytearray();stride=w*ch;prev=bytes(stride)
 for y in range(h):
  row=p[y*stride:(y+1)*stride];scan.append(f)
  for i,v in enumerate(row):
   a=row[i-ch] if i>=ch else 0;b=prev[i];c=prev[i-ch] if i>=ch else 0;predict=(0,a,b,(a+b)//2,_paeth(a,b,c))[f] if f else 0
   scan.append((v-predict)&255)
  prev=row
 data=zlib.compress(scan);step=split or len(data)
 start=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,FMT[ch],0,0,0))
 raw=start+b"".join(chunk(b"IDAT",data[i:i+step])+(chunk(b"IDAT",b"") if zeros else b"") for i in range(0,len(data),step))+chunk(b"IEND",b"")
 return raw,p,bytes(scan)
def expected(p,w,h,ch):
 counts=[0,0,0];box=[w,h,-1,-1]
 for y in range(h):
  for x in range(w):
   a=p[(y*w+x)*ch+ch-1] if ch in (2,4) else 255
   counts[0 if a==0 else 2 if a==255 else 1]+=1
   if a:box=[min(box[0],x),min(box[1],y),max(box[2],x),max(box[3],y)]
 return w,h,ch,p,tuple(box),tuple(counts)
def cases():
 raw,p,scan=encoded(32,32,4,0);header=raw[:33];iend=chunk(b"IEND",b"");c=zlib.compress(scan)
 result={}
 for ch in (1,2,3,4):
  for f in range(5):
   for sp in (0,1,17,65536):
    a,pix,_=encoded(16,16,ch,f,split=sp,zeros=sp==17);result[f"c{ch}f{f}s{sp}.png"]=(a,expected(pix,16,16,ch))
 invalid={
  "crc":raw[:-20]+bytes([raw[-20]^1])+raw[-19:],
  "truncated":raw[:-1],
  "extra-output":header+chunk(b"IDAT",zlib.compress(scan+b"\x00"))+iend,
  "short-output":header+chunk(b"IDAT",zlib.compress(scan[:-1]))+iend,
  "concatenated":header+chunk(b"IDAT",c+zlib.compress(b"x"))+iend,
  "extra-chunk":header+chunk(b"IDAT",c)+chunk(b"IDAT",b"x")+iend,
  "trailer-missing":header+chunk(b"IDAT",c[:-1])+iend,
  "closed-idat":header+chunk(b"IDAT",c[:5])+chunk(b"tEXt",b"Info\x00a")+chunk(b"IDAT",c[5:])+iend,
  "bad-filter":header+chunk(b"IDAT",zlib.compress(bytes([5])+scan[1:]))+iend,
  "trailing":raw+b"X"}
 return result,{k+".png":v for k,v in invalid.items()}
def ui_fixture():
 from glb_texture_reduce_fixture065 import png
 pixels=random.Random(69).randbytes(1024*1024*4)
 raw=png(1024,1024,pixels,4)
 _,_,_,_,box,counts=expected(pixels,1024,1024,4)
 zero,partial,opaque=counts
 return {"alpha.png":raw,"bad.png":raw[:-12]},f"całkowicie przezroczyste {zero}, częściowo przezroczyste {partial}, nieprzezroczyste {opaque} (z {1024*1024})",f"x {box[0]}–{box[2]}, y {box[1]}–{box[3]}"
