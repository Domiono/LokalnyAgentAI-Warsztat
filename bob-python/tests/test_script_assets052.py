import tempfile,unittest
from pathlib import Path
from agent import Workspace
from script_assets052 import report,run,request
class Assets052Tests(unittest.TestCase):
 def test_bounded_literal_resources(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);(p/'project.godot').write_text('config_version=5');(p/'icon.png').write_bytes(b'fake asset')
   source='''extends "res://missing.gd"
const ICON = preload("res://icon.png")
var missing = load("res://missing.tscn")
var dynamic = load(path)
# var ignored = preload("res://ignore.png")
var text = 'var fake = load("res://fake")'
const BAD = preload("res://../token.txt")
const UID = preload("uid://abc")
'''
   (p/'main.gd').write_text(source)
   result=run(Workspace(d),'main.gd')
   self.assertIn("istnieje 1; brak 2; niepotwierdzone 2",result)
   self.assertNotIn("token.txt",result);self.assertNotIn("ignore.png",result);self.assertNotIn("res://fake",result)
   self.assertIn("UID wymaga Godot",result);self.assertEqual((p/'main.gd').read_text(),source)
   self.assertIn("Kontrola ograniczona",report('"""\nconst C=preload("res://fake")\n"""',d))
   self.assertEqual(request("Sprawdź zależności w pliku main.gd"),"main.gd")
