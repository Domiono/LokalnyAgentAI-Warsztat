import struct,zlib
def png(channels,pixels):
 w,h=2,2
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+pixels[y*w*channels:(y+1)*w*channels] for y in range(h))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if channels==4 else 2,0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'')
FILES={'rgba.png':png(4,bytes([10,20,30,0,40,50,60,128,70,80,90,255,100,110,120,255])),'rgb.png':png(3,bytes(range(12))),'existing.png':png(3,bytes(range(12)))}
