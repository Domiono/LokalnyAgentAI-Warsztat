import os,sys,io,json,hashlib,tempfile,time,tracemalloc,unittest,zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import project_model_save064 as previous
from project_model_save_stream069 import stage,save_staged
from glb_save_stream_fixture069 import large_bundle,ui_source
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
class TestGlbSaveStream069(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.archive,cls.raw,cls.metrics=large_bundle()
 def test_actual_peak_and_exact_file(self):
  stats={}
  for which in ("old","new"):
   with tempfile.TemporaryDirectory() as td:
    d=Path(td);tracemalloc.start();start=time.monotonic()
    if which=="old":
     raw,m=previous.extract(self.archive);previous.save(d,"copy.glb",raw)
    else:
     with stage(self.archive) as (p,n,sha,m):
      self.assertEqual(n,len(self.raw));self.assertEqual(sha,hashlib.sha256(self.raw).hexdigest())
      save_staged(d,"copy.glb",p,n,sha)
     self.assertFalse(p.exists())
    elapsed=time.monotonic()-start;peak=tracemalloc.get_traced_memory()[1];tracemalloc.stop();stats[which]=(peak,elapsed)
    self.assertEqual(m,self.metrics);self.assertEqual((d/"copy.glb").read_bytes(),self.raw)
    self.assertEqual([x.name for x in d.iterdir()],["copy.glb"])
  print("GLB save stream069",json.dumps(dict(archive_bytes=len(self.archive),model_bytes=len(self.raw),peak_and_seconds=stats)),flush=True)
  self.assertGreater(stats["old"][0]-stats["new"][0],8*1024*1024)
 def test_invalid_archive_collision_and_failure(self):
  def packed(entries):
   b=io.BytesIO()
   with zipfile.ZipFile(b,"w") as z:
    for name,data in entries:z.writestr(name,data)
   return b.getvalue()
  for bad in (packed([("../model.glb",self.raw[:100])]),packed([("model.glb",self.raw[:100]),("MODEL.GLB",self.raw[:100])]),packed([("model.glb",b"bad model")]),self.archive[:-50]):
   with self.assertRaises((ValueError,KeyError,zipfile.BadZipFile)):
    with stage(bad):self.fail("invalid archive accepted")
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   with stage(self.archive) as (p,n,sha,m):
    (d/"copy.glb").write_bytes(b"existing")
    with self.assertRaises(FileExistsError):save_staged(d,"COPY.glb",p,n,sha)
    self.assertEqual((d/"copy.glb").read_bytes(),b"existing")
    # Changed staged copy is held before opening destination.
    with p.open("r+b") as f:f.seek(40);x=f.read(1);f.seek(40);f.write(bytes([x[0]^1]))
    with self.assertRaises(RuntimeError):save_staged(d,"new.glb",p,n,sha)
    self.assertFalse((d/"new.glb").exists())
   self.assertFalse(p.exists())
 def test_actual_chat_save_and_collision(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td);p=d/"prop.glb";raw=ui_source();p.write_bytes(raw)
   state=State(Workspace(d),Memory(":memory:"),PhotoOnlyModel());q="Przygotuj render sceny GLB prop.glb z ukosa swiatlo studyjne"
   try:
    r=state.action("chat_send",{"text":q});self.assertIn("wyłącznie geometrię",r["answer"])
    r=state.action("chat_send",{"text":"Zapisz ten model w projekcie jako Wlasny.glb"});self.assertIn("Zapisałem model",r["answer"])
    self.assertEqual((d/"Wlasny.glb").read_bytes(),raw)
    state.action("chat_send",{"text":q});r=state.action("chat_send",{"text":"Zapisz ten model w projekcie jako Wlasny.glb"});self.assertIn("Nie nadpisałem",r["answer"])
    self.assertEqual(p.read_bytes(),raw);self.assertEqual((d/"Wlasny.glb").read_bytes(),raw)
   finally:state.m.db.close()
if __name__=="__main__":unittest.main()
