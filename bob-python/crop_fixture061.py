"""Distinct exact pixel values including invisible RGB, synthetic only."""
import zlib,struct
W,H=16,12
def fixture(ch=4):
    pixels=bytes(v for y in range(H) for x in range(W) for v in ((x*13,y*17,(x*7+y*11)%256,0 if (x+y)%3==0 else 128 if y%2==0 else 255)[:ch]))
    def chunk(t,v):return struct.pack(">I",len(v))+t+v+struct.pack(">I",zlib.crc32(t+v)&0xffffffff)
    scan=b"".join(b"\0"+pixels[y*W*ch:(y+1)*W*ch] for y in range(H))
    return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",W,H,8,2 if ch==3 else 6,0,0,0))+chunk(b"IDAT",zlib.compress(scan))+chunk(b"IEND",b"")
def expected(ch=4):
    from png_alpha056 import decode
    p=decode(fixture(ch))[3]
    return b"".join(p[(j*W+3)*ch:(j*W+9)*ch] for j in range(2,7))
