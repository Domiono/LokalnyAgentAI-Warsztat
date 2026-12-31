import os,tempfile,base64,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,glb_fit_dims069 as m
from glb_fit_dims_fixture069 import *
class NoModel:
 def complete(self,*arg):raise ValueError("model not enabled")
class FitDims(unittest.TestCase):
 def test_state(self):
  with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{"HOME":td,"USERPROFILE":td}):
   for name,raw in FILES.items():(Path(td)/name).write_bytes(raw)
   mem=Memory(":memory:");s=gui.State(Workspace(td),mem,NoModel())
   try:
    for case in CASES:
     r=s.action("chat_send",{"text":case[0]});self.assertIn("Dopasowałem niezależne wymiary GLB",r["answer"]);archive=base64.b64decode(r["model_archive"]);verify(archive,case)
     if os.getenv("FITDIMS_EVAL"):
      d=Path(os.environ["FITDIMS_EVAL"]);d.mkdir(exist_ok=True);(d/case[1]).write_bytes(FILES[case[1]]);(d/(case[1]+".zip")).write_bytes(archive)
    for q in HOLDS:
     r=s.action("chat_send",{"text":q});self.assertEqual(r["answer"],m.BAD);self.assertNotIn("model_archive",r)
    for name,raw in FILES.items():self.assertEqual((Path(td)/name).read_bytes(),raw)
   finally:mem.db.close()
 def test_registration(self):
  j=(Path(__file__).resolve().parents[2]/"bob-android/src/pl/localagent/ai/MainActivity.java").read_text()
  self.assertEqual(j.count("GlbFitDims069.request(text)"),1);self.assertEqual(j.count('GlbFitDims069.build(getCacheDir(),raw,new double[]{Double.parseDouble(fitDims[1])/100,Double.parseDouble(fitDims[2])/100,Double.parseDouble(fitDims[3])/100},"yes".equals(fitDims[4]))'),1)
if __name__=="__main__":unittest.main()
