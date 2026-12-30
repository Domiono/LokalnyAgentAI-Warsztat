import zlib,struct
def fixture(ch=4):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 rows=[]
 for y in range(8):
  row=bytearray([0])
  for x in range(8):
   row.extend((20+x,(x*31+y*7)%256,160-y)+((x*32,) if ch==4 else ()))
  rows.append(row)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',8,8,8,6 if ch==4 else 2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')
NORMAL=fixture()
