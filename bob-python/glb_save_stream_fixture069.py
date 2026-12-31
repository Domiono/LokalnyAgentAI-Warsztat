"""Real textured GLB bundle, two big distinct referenced PNGs, no padding tricks."""
import io,json,random,zipfile,hashlib
from glb_map_dedup_fixture068 import model,texture
from material_jobs import png_bytes
from glb_scene060 import inspect
from glb_preview060 import raster
from glb_alias_validation_fixture069 import make
def large_bundle():
 images=[png_bytes(1024,1024,random.Random(seed).randbytes(1024*1024*3),3) for seed in (69,70)]+[texture(71),texture(72)]
 raw=model(images);m={};tri=[];inspect(lambda off,n:raw[off:off+n],len(raw),triangles=tri,metrics=m)
 preview=raster(tri,"iso")
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w",zipfile.ZIP_DEFLATED) as z:
  z.writestr("model.glb",raw);z.writestr("preview.png",preview);z.writestr("report.json",json.dumps(m))
 archive=b.getvalue()
 assert 6*1024*1024<len(raw)<8*1024*1024 and len(archive)<8*1024*1024
 return archive,raw,m
def ui_source():
 return make()["prop.glb"]
