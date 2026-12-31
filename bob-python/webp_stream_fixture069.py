"""Known valid small WebP plus valid large opaque unknown RIFF chunk."""
import struct,random
from webp_fixture059 import FILES
def chunk(tag,body):
 return tag+struct.pack('<I',len(body))+body+(b'\0' if len(body)&1 else b'')
def riff(body):return b'RIFF'+struct.pack('<I',len(body)+4)+b'WEBP'+body
def files():
 # WebP RIFF permits unknown chunks after the actual image. Use odd
 # synthetic payload to exercise the required zero alignment byte.
 body=FILES['lossy.webp'][12:]
 big=riff(body+chunk(b'JUNK',random.Random(69).randbytes(7*1024*1024+1)))
 # Small negatives plus malformed large lengths to prove cap/EOF/padding.
 good={'large.webp':big,**{k:v for k,v in FILES.items() if k!='bad.webp'}}
 bad={'bad.webp':FILES['bad.webp'],'truncated.webp':big[:-2],
      'pad.webp':big[:-1]+b'\xff','trailing.webp':big+b'X',
      'oversize.webp':b'RIFF'+struct.pack('<I',8*1024*1024)+b'WEBP'+body,
      'length.webp':riff(body+b'JUNK'+struct.pack('<I',0xffffffff)),
      'many.webp':riff(body+chunk(b'JUNK',b'')*256),
      'second.webp':riff(body+body),
      'vp8x.webp':riff(chunk(b'VP8X',b'\xc1'+b'\0'*9)+body)}
 return good,bad
if __name__=='__main__':
 import sys
 from pathlib import Path
 p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
 a,b=files()
 for n,body in {**a,**b}.items():(p/n).write_bytes(body)
