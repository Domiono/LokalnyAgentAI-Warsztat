import unittest
from duplicate_func055 import report,request
CASE='extends Node\nfunc move():\n\tpass\n# func move():\nclass Inner:\n\tfunc move():\n\t\tpass\nvar sample = """\nfunc move():\n"""\nstatic func move():\n\tpass\nfunc other():\n\tpass\n'
class DuplicateFunc(unittest.TestCase):
 def test_candidates(self):
  self.assertEqual(request('Sprawdź powtórzone funkcje w pliku menu.gd'),'menu.gd')
  r=report(CASE)
  self.assertIn('poziomu: 1. Rozpoznane deklaracje: 3',r)
  self.assertIn('move — wiersze 2, 11',r)
  self.assertNotIn('other —',r)
 def test_held(self):
  with self.assertRaises(ValueError):report('func x():\nvar a = """\nfunc x():')
