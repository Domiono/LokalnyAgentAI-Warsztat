import tempfile,unittest,struct,zlib
from pathlib import Path
from agent import Workspace
from png_info052 import header,run,request
def ihdr(w,h):
 b=b'IHDR'+struct.pack(">IIBBBBB",w,h,8,6,0,0,0)
 return b'\x89PNG\r\n\x1a\n'+struct.pack(">I",13)+b+struct.pack(">I",zlib.crc32(b))
class PngInfoTests(unittest.TestCase):
 def test_header_size_no_decode(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'texture.png';raw=ihdr(1024,512)+b'not a full PNG';p.write_bytes(raw)
   result=run(Workspace(d),'texture.png')
   self.assertIn("1024 × 512",result);self.assertIn("2097152 B (2.00 MiB)",result)
   self.assertIn("nie sprawdzałem całego PNG",result);self.assertEqual(p.read_bytes(),raw)
   for b in [ihdr(0,512),ihdr(1024,512)[:-1]+b'x',b'bad']:
    with self.assertRaises(ValueError):header(b)
   self.assertEqual(request("Sprawdź pamięć tekstury w pliku texture.png"),"texture.png")
