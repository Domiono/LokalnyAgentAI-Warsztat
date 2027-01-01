"""Portable exact value matcher counterpart to TypedResearchUnicodeProbe071."""
import unittest
from typed_research071 import Criterion,observation
class TypedUnicode(unittest.TestCase):
 def test_exact_value_categories_and_bound(self):
  c=Criterion('v','value','Pole: ','.')
  values=['2.4.0','Łódź ²Ⅳ_','A + B (C)-D','_abc','𐐀','A'+'0'*119,'𐐀'+'a'*119,'',' A','A ','.A','A.','A\u0301','A\u203fB','A🙂','A/B','A, B','A\tB','A'+'0'*120,'𐐀'+'a'*120]
  for i,s in enumerate(values):
   v=observation('Pole: '+s+'.',c)
   self.assertEqual(v is not None,i<7,repr(s))
   if v is not None:
    self.assertEqual(v['display'],s);self.assertEqual((v['start'],v['end']),(6,6+len(s)))
if __name__=='__main__':unittest.main(verbosity=2)
