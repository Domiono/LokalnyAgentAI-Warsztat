import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui
class NoModel:
 def complete(self,*a):raise AssertionError
def fixture():
 return {"scene.tscn":b'[gd_scene format=3]\n[ext_resource path="res://asset.gd" type="Script" id="1"]\n[ext_resource path="res://missing.png" type="Texture2D" id="2"]\n[ext_resource path="uid://example" id="3"]\n[ext_resource path="res://token.txt" id="4"]\n[node name="Root" type="Node"]\n[node name="Child" type="Node" parent="."]\n',"asset.gd":b'extends Node\n'}
class Summary(unittest.TestCase):
 def test_named_static_scene(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);files=fixture()
   for k,v in files.items():(root/k).write_bytes(v)
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   r=s.action("chat_send",{"text":"Sprawdź zasoby sceny w pliku scene.tscn"})["answer"]
   for expected in ("węzłów: 2","odwołania: 4","Istniejące: 1","brakujące: 1","UID wymagające silnika: 1","niepotwierdzone: 1","res://missing.png","nie uruchomiłem sceny"):self.assertIn(expected,r)
   self.assertNotIn("token.txt",r)
   self.assertEqual({k:(root/k).read_bytes() for k in files},files);m.db.close()
if __name__=="__main__":unittest.main()
