import unittest
from anchor_edit052 import resolve_anchor
class Anchor(unittest.TestCase):
 def test_unique(self):
  src="def a(x):\r\n    return x - 1\r\n"
  r={"path":"a.py","original":"return x - 1","replacement":["return x + 1"]}
  self.assertEqual(resolve_anchor([("a.py",src)],r)[2],src.replace("x - 1","x + 1"))
  for inp,upd in [(src+src,{}),(src,{"original":"def a(x):"}),(src,{"replacement":["return x - 1","return x + 1"]}),(src,{"replacement":["    return x + 1"]})]:
   with self.assertRaises((ValueError,SyntaxError)):resolve_anchor([("a.py",inp)],{**r,**upd})
if __name__=="__main__":unittest.main()
