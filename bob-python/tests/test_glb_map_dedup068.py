import base64,tempfile,unittest
from pathlib import Path
import glb_map_dedup068 as g
from glb_map_dedup_fixture068 import *
from agent import Memory,Workspace
import gui
class NoModel:
 def complete(self,*a):raise AssertionError
class Dedup(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as d:
   f=fixtures()
   for n,b in f.items():(Path(d)/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   try:
    r=s.action("chat_send",{"text":Q});self.assertIn("powtarzanych zapisów obrazów bezstratnie",r["answer"]);verify(base64.b64decode(r["model_archive"]),f["prop.glb"])
    for q,b in ((BAD,g.BAD),(SAME,g.SAME)):
     r=s.action("chat_send",{"text":q});self.assertEqual(r["answer"],b);self.assertNotIn("model_archive",r)
    self.assertEqual({p.name:p.read_bytes() for p in Path(d).iterdir()},f)
   finally:mem.db.close()
 def test_followup_resize_shared_payload(self):
  import glb_texture_reduce065 as resize
  from png_alpha056 import decode
  out,_,_=g.optimize(fixtures()["prop.glb"])
  result,_,r=resize.optimize(out,64);self.assertEqual(r["resized"],2)
  d,b=parse(result);self.assertEqual(d["images"][0]["bufferView"],d["images"][1]["bufferView"])
  for im in d["images"]:self.assertEqual(decode(blob(d,b,im["bufferView"]))[:2],(64,64))
  broken,b=parse(out);broken["materials"][0]["normalTexture"]={"index":1}
  with self.assertRaises(ValueError):resize.optimize(pack(broken,b),64)
 def test_no_unknown_operation(self):
  self.assertIsNone(g.request("Usuń wszystkie tekstury w modelu prop.glb"))
  self.assertIsNone(g.request("Czy są identyczne tekstury w modelu prop.glb?"))
if __name__=="__main__":unittest.main()
