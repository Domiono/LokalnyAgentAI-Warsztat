import unittest
from minimal_edit052 import apply_selection
class Minimal(unittest.TestCase):
 def test_exact_bytes(self):
  src="def a(x):\r\n    return x - 1\r\n\r\ndef b(x):\r\n    return x * 2\r\n"
  out=apply_selection([("a.py",src)],{"path":"a.py","start":2,"end":2,"replacement":["    return x + 1"]})
  self.assertEqual(out[2],src.replace("x - 1","x + 1"))
  for upd in ({"path":"../a.py"},{"start":1},{"end":5},{"replacement":["import os"]},{"replacement":["    return x - 1"]},{"replacement":["    return x + 1\n    return 0"]}):
   r={"path":"a.py","start":2,"end":2,"replacement":["    return x + 1"]};r.update(upd)
   with self.assertRaises((ValueError,SyntaxError)):apply_selection([("a.py",src)],r)
if __name__=="__main__":unittest.main()
