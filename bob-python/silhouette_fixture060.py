import struct,zlib
def png(data,w,h):
 def chunk(k,d):return struct.pack(">I",len(d))+k+d+struct.pack(">I",zlib.crc32(k+d)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(b"".join(b"\0"+data[4*y*w:4*(y+1)*w] for y in range(h))))+chunk(b"IEND",b"")
def ring():
 w,h=10,8
 data=bytes(v for y in range(h) for x in range(w) for v in (80+x*10,100+y*10,30,255 if 1<=x<=8 and 1<=y<=6 and not (3<=x<=6 and 3<=y<=4) else 0))
 return png(data,w,h)
def diagonal():
 return png(bytes(v for a in (255,0,0,255) for v in (180,50,40,a)),2,2)
