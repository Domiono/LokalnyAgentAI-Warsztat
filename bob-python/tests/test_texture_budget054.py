import tempfile,unittest,struct,zlib
from pathlib import Path
from agent import Workspace
from texture_budget054 import run,requested
def ihdr(w,h):
 chunk=b"IHDR"+struct.pack(">IIBBBBB",w,h,8,2,0,0,0)
 return b"\x89PNG\r\n\x1a\n"+struct.pack(">I",13)+chunk+struct.pack(">I",zlib.crc32(chunk))
class TestTextureBudget(unittest.TestCase):
 def test_budget(self):
  self.assertTrue(requested("Sprawdź pamięć tekstur w projekcie"))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);files={"huge.png":ihdr(4096,4096),"small.png":ihdr(256,256)+b"x"*1000,"bad.png":b"broken","secret.png":ihdr(8192,8192),"other.txt":ihdr(8192,8192)}
   for k,v in files.items():(p/k).write_bytes(v)
   r=run(Workspace(p))
   for s in ("2 nagłówków, razem 67371008 B","64.25 MiB","niepotwierdzone: 1","huge.png — 4096 × 4096, 64.00 MiB","small.png — 256 × 256, 0.25 MiB"):self.assertIn(s,r)
   for s in ("secret.png","other.txt","bad.png"):self.assertNotIn(s,r)
   self.assertLess(r.index("huge.png"),r.index("small.png"))
   self.assertEqual(files,{k:(p/k).read_bytes() for k in files})
