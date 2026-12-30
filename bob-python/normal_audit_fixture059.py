import struct,zlib
def png(w,h,color,pixels,ch):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+pixels[y*w*ch:(y+1)*w*ch] for y in range(h))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,color,0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'')
FILES={'normals.png':png(3,2,6,bytes([128,128,255,255,128,128,128,255,255,255,255,255,128,128,0,128,0,0,0,0,255,255,128,255]),4),'gray.png':png(2,2,0,bytes([0,1,2,3]),1)}
