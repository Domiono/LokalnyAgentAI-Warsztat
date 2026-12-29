import unittest
from coasting_check import detect,verify
from coding_case047 import TASK,SOURCE
class CoastCheckTests(unittest.TestCase):
 def setUp(self):self.case=detect(TASK,SOURCE)
 def test_accept_both_directions(self):
  self.assertIsNotNone(self.case)
  self.assertTrue(verify(SOURCE,SOURCE.replace("speed = speed # bug, stays same","speed = move_toward(speed, 0.0, 5.0 * delta)"),self.case))
 def test_noop_rejected(self):
  self.assertFalse(verify(SOURCE,SOURCE.replace("speed = speed # bug, stays same","speed = clampf(speed, -20.0, 20.0)"),self.case))
 def test_nonpositive_or_other_edit_rejected(self):
  for rate in ("0","-5","30","x"):
   self.assertFalse(verify(SOURCE,SOURCE.replace("speed = speed # bug, stays same",f"speed = move_toward(speed, 0.0, {rate} * delta)"),self.case))
  modified=SOURCE.replace("speed = speed # bug, stays same","speed = move_toward(speed, 0.0, 5.0 * delta)").replace("-20.0","-30.0")
  self.assertFalse(verify(SOURCE,modified,self.case))
 def test_unrelated_not_detected(self):
  self.assertIsNone(detect("Opowiedz o aucie.",SOURCE))
if __name__=="__main__":unittest.main()
