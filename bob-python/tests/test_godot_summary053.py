import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,godot_summary053 as g
class NoModel:
 def complete(self,*a):raise AssertionError
class Summary(unittest.TestCase):
 def test_named_static_project(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);files={"project.godot":b'config_version=5\n[application]\nrun/main_scene="res://absent.tscn"\n[autoload]\nGlobal="*res://missing.gd"\n[rendering]\nrenderer/rendering_method="gl_compatibility"\n',"actor.gd":b"extends RefCounted\n","scene.tscn":b"[gd_scene format=3]\n","mesh.glb":b"synthetic"}
   for k,v in files.items():(root/k).write_bytes(v)
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   r=s.action("chat_send",{"text":"Sprawdź projekt Godot"})["answer"]
   for expected in ("renderer gl_compatibility","scena startowa: brakuje pliku","GDScript: 1","TSCN: 1","GLB/GLTF: 1","brakujące jawne pliki: 1","Nie uruchomiłem Godota"):self.assertIn(expected,r)
   self.assertEqual({k:(root/k).read_bytes() for k in files},files);m.db.close()
if __name__=="__main__":unittest.main()
