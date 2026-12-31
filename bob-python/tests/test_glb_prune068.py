import base64,tempfile,unittest
from pathlib import Path
import glb_prune068 as g
from glb_prune_fixture068 import *
from agent import Memory,Workspace
import gui
class NoModel:
 def complete(self,*a):raise AssertionError
class Prune(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as d:
   f=fixtures()
   for n,b in f.items():(Path(d)/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    r=s.action("chat_send",{"text":Q});self.assertIn("Usunąłem tylko nieużywane zasoby",r["answer"]);verify(base64.b64decode(r["model_archive"]),f["prop.glb"])
    for q,b in ((BAD,g.BAD),(SAME,g.SAME)):
     r=s.action("chat_send",{"text":q});self.assertEqual(r["answer"],b);self.assertNotIn("model_archive",r)
    self.assertEqual({p.name:p.read_bytes() for p in Path(d).iterdir()},f)
   finally:mem.db.close()
 def test_remap_material_sampler_and_known_provenance(self):
  raw=actual_source();d,b=parse(raw)
  d["materials"].insert(0,{"name":"old_surface","pbrMetallicRoughness":{"baseColorFactor":[1,0,0,1]}})
  for mesh in d["meshes"]:
   for p in mesh["primitives"]:p["material"]+=1
  d["samplers"]=[{"name":"old_sampler","wrapS":33071},{"name":"live_sampler","wrapS":10497}]
  for t in d["textures"]:t["sampler"]=1
  source=pack(d,b);out,_,report=g.optimize(source);new,nb=parse(out)
  self.assertEqual(report["removed"]["materials"],1);self.assertEqual(report["removed"]["samplers"],1)
  self.assertEqual(canonical(d,b),canonical(new,nb))
  # Actual prior world-space PBR provenance retains stable node references.
  import world_pbr068,world_pbr_fixture068
  f=world_pbr_fixture068.fixtures();bundle,_,_,_=world_pbr068.prepare(f["scena.glb"],[f[k] for k in ("kolor.png","normal.png","orm.png")],"panel",.25)
  with zipfile.ZipFile(io.BytesIO(bundle)) as z:d,b=parse(z.read("model.glb"))
  d["materials"].append({"name":"unreferenced"});source=pack(d,b);out,_,report=g.optimize(source);new,nb=parse(out)
  self.assertEqual(d["extras"],new["extras"]);self.assertEqual(canonical(d,b),canonical(new,nb))
 def test_unknown(self):
  self.assertIsNone(g.request("Usuń wszystkie zasoby w modelu prop.glb"))
if __name__=="__main__":unittest.main()
