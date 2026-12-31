"""Deterministic synthetic valid PNG and uncompressed ZIP for transfer checks."""
import io,random,zipfile,struct,zlib
def png():
 def chunk(kind,data):
  return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",16,16,8,2,0,0,0))+chunk(b"IDAT",zlib.compress((b"\x00"+b"\x55\x77\x99"*16)*16))+chunk(b"IEND",b"")
def archive(index):
 rng=random.Random(index+66);raw=rng.randbytes(7*1024*1024)
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
  meta=zipfile.ZipInfo("synthetic_payload.bin",(2026,1,1,0,0,0));z.writestr(meta,raw)
 return out.getvalue()
