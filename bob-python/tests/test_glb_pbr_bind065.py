import base64,hashlib,io,tempfile,unittest,zipfile,json,struct,zlib
from pathlib import Path
import glb_pbr_bind065 as g
from glb_pbr_bind_fixture065 import Q,BAD,fixtures,verify
from material_jobs import png_bytes
from agent import Memory,Workspace
import gui
def translucent_png():
 def chunk(k,data):return struct.pack(">I",len(data))+k+data+struct.pack(">I",zlib.crc32(k+data)&0xffffffff)
 raw=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",8,8,8,6,0,0,0))+chunk(b"IDAT",zlib.compress((b"\0"+bytes([10,30,40,128])*8)*8))+chunk(b"IEND",b"")
 from png_alpha056 import decode
 assert decode(raw)[5]==(0,64,0)
 return raw
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestGlbPbrBind(unittest.TestCase):
 def test_ui_entrypoint_geometry_and_non_destructive(self):
  with tempfile.TemporaryDirectory() as d:
   f=fixtures()
   for n,b in f.items():(Path(d)/n).write_bytes(b)
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel())
   r=s.action("chat_send",{"text":Q});self.assertIn("trzema mapami PBR",r["answer"]);verify(base64.b64decode(r["model_archive"]),f)
   self.assertEqual({p.name:p.read_bytes() for p in Path(d).iterdir()},f)
   r=s.action("chat_send",{"text":BAD});self.assertEqual(r["answer"],g.BAD);self.assertNotIn("model_archive",r)
   mem.db.close()
 def test_bad_texture_and_path(self):
  f=fixtures();raw=f["prop.glb"];m=[f["color.png"],f["normal.png"],f["orm.png"]]
  for bad in ([m[0][:-1],m[1],m[2]],[m[0],png_bytes(4,4,bytes([128,128,255])*16,3),m[2]],[translucent_png(),m[1],m[2]]):
   with self.assertRaises((ValueError,TypeError)):g.bind(raw,bad,"paint")
  with self.assertRaises(ValueError):g.bind(raw,m,"missing")
  self.assertIsNone(g.request("Czy można nałożyć tekstury na model?"))
if __name__=="__main__":unittest.main()
