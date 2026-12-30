import tempfile,unittest
from pathlib import Path
from agent import Workspace
from godot_input_usage054 import run,requested,usages
CONF='[input]\nmove={\n"events":[]\n}\n'
BODY='''extends Node
func step():
    if Input.is_action_pressed(&"move"):
        pass
    if Input.is_action_just_pressed("jump"):
        pass
    if Input.get_action_strength('ui_accept') > 0:
        pass
    var a = "Input.is_action_pressed('fake')"
    # Input.is_action_pressed("fake2")
    var b = """
    Input.is_action_just_released("fake3")
    """
    var c = my.Input.is_action_pressed("fake4")
'''
class TestUsage(unittest.TestCase):
 def test_crosscheck(self):
  self.assertTrue(requested("Sprawdź brakujące akcje sterowania Godot"))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d);files={"project.godot":CONF,"player.gd":BODY,"secret.gd":"Input.is_action_pressed('private_act')"}
   for k,v in files.items():(p/k).write_text(v)
   r=run(Workspace(p))
   for v in ("GDScript: 3","project.godot: 1","akcje ui_ pominięte: 1","player.gd:5 — jump"):self.assertIn(v,r)
   for v in ("fake","private_act","secret.gd","player.gd:3","ui_accept"):self.assertNotIn(v,r)
   self.assertEqual(files,{k:(p/k).read_text() for k in files})
 def test_unclosed(self):
  self.assertEqual(usages('"""\nInput.is_action_pressed("fake")'),([],True))
