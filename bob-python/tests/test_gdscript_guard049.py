import unittest
from gdscript_guard049 import issue
def script(body,types="x: float, y: float",ret="float"):
 return "extends RefCounted\n\nfunc step("+types+") -> "+ret+":\n"+body+"\n"
class Guard(unittest.TestCase):
 def test_invalid_simple_shapes(self):
  self.assertIn("operand float",issue(script("    return (x + y) % 360")))
  self.assertIn("deklaracji var",issue(script("    n = x + y\n    return clampf(n, 0.0, 100.0)")))
  self.assertIn("operand float",issue(script("    var n = x + y\n    return n % 360")))
 def test_valid_simple_shapes(self):
  for body in ("    return fposmod(x + y, 360.0)","    var n = x + y\n    return clampf(n, 0.0, 100.0)","    return x * y;","    return int(x) % 360"):
   self.assertIsNone(issue(script(body)),body)
  self.assertIsNone(issue(script("    return x % y","x: int, y: int","int")))
  self.assertIsNone(issue(script("    return x + y % 2","x: float, y: int")))
  self.assertIsNone(issue(script("    var n = x > y\n    return 0")))
 def test_avoid_claim_for_complex(self):
  self.assertIsNone(issue("extends Node\nvar counter=0\nfunc other():\n    counter+=1"))
