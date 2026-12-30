import struct,zlib
def png(w,h,color,ch=4,raw=None):
 def chunk(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if ch==4 else 2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+(raw[y*w*ch:(y+1)*w*ch] if raw is not None else color*w) for y in range(h))))+chunk(b'IEND',b'')
COLORS=[bytes([255,0,0,255]),bytes([0,255,0,128]),bytes([0,0,255,0]),bytes([100,120,140,255])]
FILES={f'{name}.png':png(2,2,c) for name,c in zip('abcd',COLORS)};FILES['wrong.png']=png(1,2,COLORS[0]);FILES['existing.png']=FILES['a.png']
FILES['a.png']=png(2,2,COLORS[0],raw=bytes([255,0,0,255, 170,0,0,128, 200,50,0,64, 90,10,20,0]))
