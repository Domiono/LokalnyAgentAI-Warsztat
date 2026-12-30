import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,godot_scene_cycles058 as c
from scene_cycles_fixture058 import FILES
class NoModel:
 def complete(self,*a):raise AssertionError
class Cycles(unittest.TestCase):
 def test_scan(self):
  text='[gd_scene format=3]\n[ext_resource type="Script" path="res://ignored.gd" id="1"]\n[ext_resource type="PackedScene" path="res://sub/a.tscn" id="2"]\n[node name="A" type="Node"]\n';self.assertEqual(c.scan(text),({'sub/a.tscn'},False));self.assertTrue(c.scan('[gd_scene format=3]\n[ext_resource type="PackedScene" path="uid://abcdef" id="1"]\n')[1]);self.assertEqual(c.scan(FILES['self.tscn'])[0],{'self.tscn'})
  r=c.report({'a':{'b'},'b':{'a'},'self':{'self'},'outside':{'absent'}},False,0);self.assertIn('grupy cykli scen 2, poza zakresem 1',r);self.assertIn('• a, b',r);self.assertIn('Zakres niepełny',r)
 def test_chat(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for name,data in FILES.items():(root/name).write_text(data)
   m=Memory(root/'m.sqlite');s=gui.State(Workspace(root),m,NoModel());r=s.action('chat_send',{'text':'Sprawdź cykle scen Godot'})['answer'];self.assertIn('grupy cykli scen 2, poza zakresem 1',r);self.assertIn('a.tscn, b.tscn',r);self.assertEqual({name:(root/name).read_text() for name in FILES},FILES);m.db.close()
