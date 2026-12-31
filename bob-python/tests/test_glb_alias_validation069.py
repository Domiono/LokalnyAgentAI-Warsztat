import hashlib,io,json,sys,time,unittest,statistics,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from unittest.mock import patch
import scene_render066 as new
import scene_alias_reference069 as ref
from glb_alias_validation_fixture069 import make
from scene_render_fixture066 import verify_bundle
from glb_texture_reduce_fixture065 import parse,pack

class TestGlbAliasValidation069(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.files=make()
 def test_actual_latency_exact_output(self):
  raw=self.files["prop.glb"];sha=hashlib.sha256(raw).hexdigest();r=new.recipe(raw,"threequarter","studio")
  timings={"old":[],"new":[]}
  for i in range(3):
   for label,fn in (("old",ref.old_scene),("new",new.scene)):
    t=time.perf_counter();v=fn(raw);timings[label].append(time.perf_counter()-t)
    if label=="old":before=v
    else:self.assertEqual(before,v)
  expected={"embedded_images":4,"decoded_texels_bound":4*1024*1024}
  self.assertEqual(before[2],expected)
  with patch.object(new,"scene",ref.old_scene):old_bundle,old_png=new.prepare_archive(raw,r)
  result,png=new.prepare_archive(raw,r)
  self.assertEqual(png,old_png)
  with zipfile.ZipFile(io.BytesIO(old_bundle)) as a,zipfile.ZipFile(io.BytesIO(result)) as b:
   self.assertEqual(a.namelist(),b.namelist())
   for name in a.namelist():self.assertEqual(a.read(name),b.read(name))
  verify_bundle(result,raw)
  self.assertEqual(hashlib.sha256(raw).hexdigest(),sha)
  med={k:statistics.median(v) for k,v in timings.items()}
  print("GLB alias validation069",json.dumps(dict(bytes=len(raw),sha=sha,timings=timings,median=med)),flush=True)
  self.assertGreater(med["old"],med["new"]*2.0)
 def test_decode_once_and_invalid_still_rejected(self):
  raw=self.files["prop.glb"]
  with patch.object(new,"decode",wraps=new.decode) as count:
   new.scene(raw);self.assertEqual(count.call_count,1)
  for name in ("wrongmime.glb","limit.glb","corrupt.glb"):
   for fn in (ref.old_scene,new.scene):
    with self.assertRaises((ValueError,TypeError,KeyError,IndexError)):fn(self.files[name])
  # Different range even if same MIME and size must validate independently.
  d,data=parse(make(128)["prop.glb"]);v=d["bufferViews"][d["images"][0]["bufferView"]];start=v["byteOffset"];length=v["byteLength"]
  newoff=len(data);data+=data[start:start+length]
  i=len(d["bufferViews"]);d["bufferViews"].append(dict(v,byteOffset=newoff));d["images"][3]["bufferView"]=i
  raw=pack(d,data)
  with patch.object(new,"decode",wraps=new.decode) as count:
   new.scene(raw);self.assertEqual(count.call_count,2)

if __name__=="__main__":unittest.main()
