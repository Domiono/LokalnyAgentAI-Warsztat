import unittest,tempfile,copy
from pathlib import Path
from types import SimpleNamespace
import glb_fit062
from glb_fit_fixture062 import FILES,verify,split
from glb_preview_fixture060 import fixture
class Fit(unittest.TestCase):
 def test_fit(self):
  import io,zipfile,json
  out,png,r=glb_fit062.fit(FILES["model.glb"],180,True)
  b=io.BytesIO()
  with zipfile.ZipFile(b,"w") as z:
   z.writestr("model.glb",out);z.writestr("preview.png",png);z.writestr("report.json",json.dumps(r))
  verify(b.getvalue())
  self.assertAlmostEqual(glb_fit062.fit(FILES["model.glb"],180,False)[2]["new_min_y_m"],.9)
  with self.assertRaises(ValueError):glb_fit062.fit(FILES["skinned.glb"],180,True)
  d,_=split(FILES["model.glb"]);d["images"]=[{"uri":"https://example.invalid/a.png"}]
  with self.assertRaises(ValueError):glb_fit062.fit(fixture(d),180,True)
  with self.assertRaises(ValueError):glb_fit062.fit(FILES["model.glb"],0,True)
 def test_request(self):
  self.assertEqual(glb_fit062.request("Dopasuj model GLB model.glb do wysokości 180 cm i ustaw na ziemi"),("model.glb",180,True))
  self.assertEqual(glb_fit062.request("Przeskaluj model GLB model.glb do wysokosci 180cm"),("model.glb",180,False))
