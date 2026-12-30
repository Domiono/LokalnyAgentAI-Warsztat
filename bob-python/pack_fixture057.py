import zlib,struct
def fixture(channel,w=8,h=8):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+bytes((20+x if channel==0 else 90+y if channel==1 else (x*17+y*3)%256) for x in range(w)) for y in range(h))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,0,0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'')
FILES={'ao.png':fixture(0),'rough.png':fixture(1),'metal.png':fixture(2),'bad.png':fixture(2,7)}
