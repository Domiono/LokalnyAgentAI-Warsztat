import io,json,tempfile,unittest,zipfile
from pathlib import Path
from material_jobs import png
from pbr_verify054 import map_check,archive_report,NAMES,requested
class TestPbr(unittest.TestCase):
 def test_png(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"a.png";n=256
   png(p,n,n,bytes([125])*n*n*3,3);raw=p.read_bytes()
   self.assertTrue(map_check(raw,n,3))
   bad=bytearray(raw);bad[-1]^=1
   with self.assertRaises(ValueError):map_check(bytes(bad),n,3)
   data=bytearray([125])*n*n*3;data[0]=0;png(p,n,n,bytes(data),3);self.assertFalse(map_check(p.read_bytes(),n,3))
 def test_archive(self):
  self.assertTrue(requested("Sprawdź ostatni materiał PBR"))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);n=256
   for i,name in enumerate(NAMES):
    channels=3 if i<2 else 1;png(p/name,n,n,bytes([120])*n*n*channels,channels)
   out=io.BytesIO()
   with zipfile.ZipFile(out,"w") as z:
    for name in NAMES:z.write(p/name,name)
    z.writestr("report.json",json.dumps({"recipe":{"resolution":n},"maps":list(NAMES)}))
   self.assertIn("4/4 map poprawnych strukturalnie, 4/4",archive_report(out.getvalue(),(p/NAMES[0]).read_bytes()))
   with self.assertRaises(ValueError):archive_report(out.getvalue(),b"different")
 def test_utf8_generator_reports(self):
  from material_jobs import generate,preset
  from material_photo import generate_from_image
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);generate(preset("brick",256,42),p/"generated")
   png(p/"source.png",32,32,bytes([120])*32*32*3,3)
   generate_from_image(p/"source.png",p/"photo",256,.8,1.3)
   for name in ("generated","photo"):
    r=json.loads((p/name/"report.json").read_bytes().decode("utf-8"))
    self.assertTrue(r["note"])
