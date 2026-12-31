"""Numerical PCM test vectors, no musical material, generated locally."""
import struct
from hashlib import sha256
from pathlib import Path
import sys
def chunk(tag,body):
 return tag+struct.pack("<I",len(body))+body+(b"\x00" if len(body)&1 else b"")
def riff(*parts):
 body=b"WAVE"+b"".join(parts)
 return b"RIFF"+struct.pack("<I",len(body))+body
def build(pcm,channels=2,rate=48000,extras=True):
 fmt=chunk(b"fmt ",struct.pack("<HHIIHH",1,channels,rate,rate*channels*2,channels*2,16))
 return riff(*( ([chunk(b"JUNK",b"abc")] if extras else [])+[fmt,chunk(b"data",pcm)]+([chunk(b"LIST",b"tail!")] if extras else [])))
def cases():
 pcm=struct.pack("<8h",-32768,32767,16384,-16384,0,1,-1,4096)
 large=build(pcm*480000)
 small=build(pcm,1,8000)
 return {"large.wav":large,"mono.wav":small,"truncated.wav":large[:-1],"trailing.wav":small+b"extra",
 "duplicate.wav":riff(chunk(b"fmt ",struct.pack("<HHIIHH",1,1,8000,16000,2,16)),chunk(b"data",pcm),chunk(b"data",pcm)),
 "badlength.wav":small[:16]+b"\xff\xff\xff\xff"+small[20:],
 "badfmt.wav":build(pcm,3,48000),"oddpcm.wav":build(b"abc",1,8000),
 "beforefmt.wav":riff(chunk(b"data",pcm),chunk(b"fmt ",struct.pack("<HHIIHH",1,1,8000,16000,2,16)))}
if __name__=="__main__":
 d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
 for name,b in cases().items():(d/name).write_bytes(b)
 print("Generated exact numeric fixtures",[(name,len(b),sha256(b).hexdigest()) for name,b in cases().items()])
