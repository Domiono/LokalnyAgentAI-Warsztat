"""Synthetic remote ZIP transport data, not a Blender-generated asset."""
import hashlib,io,json,random,struct,zipfile,zlib,sys
from pathlib import Path
from lazy_archive_fixture066 import png as preview_png

def noise_png(width,height,seed):
 def chunk(kind,data):
  return struct.pack(">I",len(data))+kind+data+struct.pack(">I",zlib.crc32(kind+data)&0xffffffff)
 rng=random.Random(seed)
 raw=b"".join(b"\0"+rng.randbytes(width*3) for _ in range(height))
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",width,height,8,2,0,0,0))+chunk(b"IDAT",zlib.compress(raw,1))+chunk(b"IEND",b"")
def zip_bytes(rows):
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",compression=zipfile.ZIP_STORED) as z:
  for name,raw in rows:
   item=zipfile.ZipInfo(name,(2027,1,1,0,0,0));z.writestr(item,raw)
 return out.getvalue()
def fixture():
 preview=preview_png()
 asset=b'{"asset":{"version":"2.0"}}';asset+=b" "*((-len(asset))%4)
 glb=struct.pack("<4sIIII",b"glTF",2,20+len(asset),len(asset),0x4e4f534a)+asset
 # Blender bytes are deliberately a synthetic placeholder accepted by the
 # established archive metadata policy; no claim of usable geometry here.
 rows=[("preview.png",preview),("validated.json",b'{"glb_verified":true}'),("report.json",b'{"fixture":true}'),
       ("model.glb",glb),("model.blend",b"SYNTHETIC BLENDER BYTES"),
       ("texture-a.png",noise_png(1024,1024,67)),("texture-b.png",noise_png(1190,1190,68))]
 model=zip_bytes(rows);assert 7*1024*1024<len(model)<=8*1024*1024
 photo=noise_png(512,512,69)
 photozip=zip_bytes([("image.png",photo),("report.json",json.dumps({"sha256":hashlib.sha256(photo).hexdigest()}).encode())])
 return model,preview,photozip,photo
if __name__=="__main__":
 dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True)
 model,preview,photozip,photo=fixture()
 for name,raw in [("model.zip",model),("preview.png",preview),("photo.zip",photozip),("photo.png",photo)]:
  (dest/name).write_bytes(raw);print(name,len(raw),hashlib.sha256(raw).hexdigest())
