import tempfile,unittest
from pathlib import Path
from ui_label055 import request,repair,prepare
from agent import Workspace
class UiLabel(unittest.TestCase):
 def test_exact(self):
  raw='extends Control\r\nfunc _ready():\r\n\t$Button.text = "Start" # label\r\n\tvar path = "Start"\r\n\t# $Other.text = "Start"\r\n'
  expected=raw.replace('$Button.text = "Start"','$Button.text = "Graj"')
  self.assertEqual(request('Zamień napis "Start" na "Graj" w pliku menu.gd'),("Start","Graj","menu.gd"))
  self.assertEqual(repair(raw,"Start","Graj"),expected)
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'menu.gd';p.write_bytes(raw.encode())
   w=Workspace(d);change=prepare(w,("Start","Graj","menu.gd"))
   self.assertEqual(p.read_bytes(),raw.encode())
   w.apply(change['proposal']);self.assertEqual(p.read_bytes(),expected.encode())
 def test_hold(self):
  for src in ('label.text = "Start"\nother.text = "Start"', 'var x = "Start"', 'var x = """\nlabel.text = "Start"\n"""'):
   with self.assertRaises(ValueError):repair(src,"Start","Graj")
  with self.assertRaises(ValueError):repair('label.text = "Start"',"Start",'bad"')
