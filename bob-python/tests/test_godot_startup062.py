from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from godot_startup062 import run,request
from godot_startup_fixture062 import FILES
class StartupTests(unittest.TestCase):
 def test_closure(self):
  with TemporaryDirectory() as td:
   root=Path(td)
   for p,b in FILES.items():(root/p).write_bytes(b)
   a=run(SimpleNamespace(root=root))
   for phrase in ("punkty wejścia 2","Brakujące jawne ścieżki: 2","main.tscn → child.tscn → child.gd → missing.tres","state.gd → missing_base.gd"):self.assertIn(phrase,a)
   self.assertNotIn("unused_missing",a)
   self.assertEqual(FILES,{p:(root/p).read_bytes() for p in FILES})
 def test_uid_and_cycle(self):
  with TemporaryDirectory() as td:
   root=Path(td)
   (root/"project.godot").write_text('[application]\nrun/main_scene="uid://abc"\n[autoload]\nGlobal="*res://state.gd"\n')
   (root/"state.gd").write_text('extends "res://state.gd"\nvar x=load(path)\n')
   a=run(SimpleNamespace(root=root))
   self.assertIn("sprawdzone ścieżki 1",a);self.assertIn("Zakres niepełny",a);self.assertIn("niepotwierdzone: 1",a)
   self.assertTrue(request("Dlaczego projekt Godot nie startuje?"))
