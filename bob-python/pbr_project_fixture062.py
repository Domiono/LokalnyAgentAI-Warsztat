import struct,zlib
def png(w,h,c,pixels):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 scan=b''.join(b'\0'+pixels[y*w*c:(y+1)*w*c] for y in range(h))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,{1:0,3:2,4:6}[c],0,0,0))+chunk(b'IDAT',zlib.compress(scan))+chunk(b'IEND',b'')
FILES={"material/basecolor.png":png(2,2,4,bytes([0,0,0,255,255,0,0,128,0,0,0,255,255,0,0,255])),
"material/normal.png":png(2,2,3,bytes([128,128,255,128,128,128,128,128,0,255,255,255])),
"material/roughness.png":png(2,2,1,bytes([80]*4)),
"material/height.png":png(1,2,1,bytes([0,255]))}
EXPECTED=("różnica krawędzi X 510/2","Alfa < 255: 1","Długość wektora poza 0.8–1.2: 2/4; ujemny Z: 1/4","Zakres danych: 80–80","Mapy mają różne wymiary","Łączny szacunek RGBA8 z pełnymi mipmapami: 72 B")
