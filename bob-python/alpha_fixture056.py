"""Synthetic PNG bytes for exact alpha checks; no external image."""
import zlib,struct
def fixture():
 w=h=8
 def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
 rows=[]
 for y in range(h):
  row=bytearray([0])
  for x in range(w):
   a=255 if 2<=x<=5 and 1<=y<=6 else 128 if x==1 and y==3 else 0
   row.extend((20,90,160,a))
  rows.append(row)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(rows)))+chunk(b"IEND",b"")
ALPHA=fixture()
