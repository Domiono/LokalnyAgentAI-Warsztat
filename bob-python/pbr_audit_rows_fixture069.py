"""Numerical, deterministic PNG pixels for local metrics (not artistic material)."""
import random,struct,zlib,hashlib,sys
from pathlib import Path
from png_stream_fixture069 import chunk,encoded,cases as png_cases
FMT={1:0,2:4,3:2,4:6}
def png(w,h,ch,seed):
 p=random.Random(seed).randbytes(w*h*ch);stride=w*ch
 z=zlib.compress(b"".join(b"\0"+p[y*stride:(y+1)*stride] for y in range(h)),1)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,FMT[ch],0,0,0))+b"".join(chunk(b"IDAT",z[i:i+65536]) for i in range(0,len(z),65536))+chunk(b"IEND",b"")
def files():
 names=("basecolor","normal","roughness","height");channels=(4,3,1,1)
 result={f"material/{name}.png":png(1024,1024,ch,69+i) for i,(name,ch) in enumerate(zip(names,channels))}
 for i,(name,ch) in enumerate(zip(names,(2,4,3,1))):
  result[f"small/{name}.png"]=encoded(13+i,17-i,ch,i+1,seed=12+i,split=17,zeros=True)[0]
 for name in names:result[f"broken/{name}.png"]=result[f"small/{name}.png"]
 result["broken/height.png"]=result["broken/height.png"][:-12]
 return result
if __name__=="__main__":
 d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
 for name,raw in files().items():
  p=d/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);print(name,len(raw),hashlib.sha256(raw).hexdigest())
 good,bad=png_cases()
 for name,(raw,_) in good.items():
  p=d/"filters"/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 for name,raw in bad.items():
  p=d/"invalid"/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
