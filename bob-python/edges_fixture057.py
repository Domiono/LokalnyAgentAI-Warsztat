import zlib,struct
def fixture(flat=False):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 rows=[]
 for y in range(2):
  row=bytearray([0])
  for x in range(3):
   n=40 if flat else (40+x*5+y*20)
   row.extend((n,n,n,255))
  rows.append(row)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',3,2,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b'')
FILES={'tile.png':fixture(),'flat.png':fixture(True),'bad.png':fixture()[:-6]}
