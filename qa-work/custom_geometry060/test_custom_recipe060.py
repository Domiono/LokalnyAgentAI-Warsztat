import copy,unittest
from custom_recipe060 import convert
class Custom(unittest.TestCase):
 def setUp(self):
  self.r={"name":"phone_stand","materials":[{"id":"wood","color":[.3,.16,.08],"texture":"wood"}],"parts":[{"name":"base","shape":"box","position":[0,0,.03],"size":[.20,.15,.06],"rotation":[0,0,0],"material":"wood"},{"name":"upright","shape":"box","position":[0,.02,.12],"size":[.18,.025,.12],"rotation":[0,0,0],"material":"wood"}]}
 def test_non_template(self):
  r=convert(self.r);self.assertEqual(r["name"],"phone_stand");self.assertEqual(len(r["parts"]),2)
 def test_unsafe_and_malformed(self):
  for key,val in [("script","print(1)"),("size",[1,2,float("nan")]),("size",[1,2,9]),("position",[9,0,0]),("material","../file")]:
   r=copy.deepcopy(self.r);r["parts"][0][key]=val
   with self.assertRaises((ValueError,TypeError)):convert(r)
  r=copy.deepcopy(self.r);r["parts"]*=5
  with self.assertRaises(ValueError):convert(r)

from custom_recipe060 import parse_compact
class Compact(unittest.TestCase):
 def test_protocol(self):
  text="NAME shelf\nMAT wood 0.4 0.2 0.1 wood\nPART base box 0 0 0.03 0.2 0.15 0.06 0 0 0 wood\nEND"
  self.assertEqual(parse_compact(text)["name"],"shelf")
  for bad in [text+"\nRUN anything",text.replace("END",""),text.replace("0.2 0.15","nan 0.15"),text.replace("base box","base shell")]:
   with self.assertRaises((ValueError,TypeError)):parse_compact(bad)

from custom_recipe060 import parse_cm
class Centimetres(unittest.TestCase):
 def test_protocol(self):
  text="NAME shelf\nMAT wood wood 0.4 0.2 0.1\nPART box base 0 0 3 20 15 6 0 0 0 wood\nEND"
  p=parse_cm(text)["parts"][0]
  self.assertEqual(p["position"],[0,0,.03])
  self.assertEqual(p["size"],[.2,.15,.06])
  for bad in (text.replace("END",""),text.replace("20 15","nan 15"),text.replace("box base","code base")):
   with self.assertRaises((ValueError,TypeError)):parse_cm(bad)

from custom_recipe060 import parse_rel
class Relations(unittest.TestCase):
 def test_deterministic_attachments(self):
  text="NAME demo\nMAT wood wood 0.4 0.2 0.1\nPART base box 20 15 6 0 0 0 wood none GROUND\nPART post box 4 4 10 0 0 0 wood base TOP\nEND"
  a,b=parse_rel(text)["parts"]
  self.assertAlmostEqual(a["position"][2],.03)
  self.assertAlmostEqual(b["position"][2]-.05,.06)
  for bad in (text.replace("base TOP","missing TOP"),text.replace("base TOP","base RUN"),text.replace("none GROUND","post TOP")):
   with self.assertRaises((ValueError,TypeError)):parse_rel(bad)
