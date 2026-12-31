import unittest,tempfile,base64
from pathlib import Path
from agent import Workspace,Memory
from creative_recipe import CreativeJobs
import gui,natural_composition066 as n,composition_model066 as c
from bridge_layout_fixture067 import Q,Q2,BAD,BAD2,verify
class NoModel:
 def complete(self,*arg):raise AssertionError
class Bridge(unittest.TestCase):
 def test_general_geometry(self):
  for i,q in enumerate((Q,Q2),1):verify(n.build(n.request(q))[2],i)
  for q in (BAD,BAD2,Q.replace("Na obu bokach","Na obu podstawie"),Q.replace("Na obu bokach","Na obu wspornikach")):
   with self.assertRaises(ValueError):n.build(n.request(q))
  q="Zbuduj model 3D z ukladu: brazowa bryla podstawa 80x40x4 cm na ziemi; czarna bryla bok 4x36x35 cm po dwoch stronach podstawa wzdluz x odsun 2 cm; szara bryla polka 80x40x3 cm na obu bok"
  r=c.layout_recipe(c.request(q));self.assertEqual(len(r["parts"]),4)
 def test_actual_chat(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=gui.State(Workspace(d),mem,NoModel());s.creative=CreativeJobs(Path(d)/"creative")
   try:
    for i,q in enumerate((Q,Q2),1):
     res=s.action("chat_send",{"text":q});self.assertIn("pełne pokrycie obu prostokątnych podpór",res["answer"]);verify(base64.b64decode(res["model_archive"]),i)
    for q in (BAD,BAD2):
     res=s.action("chat_send",{"text":q});self.assertIn("Nie utworzyłem modelu z opisu",res["answer"]);self.assertNotIn("model_archive",res)
   finally:mem.db.close()
