"""Actual Godot engine proof ONLY for owned synthetic fixture, no user's project."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from godot_node_fixture067 import *
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 root=Path(d)/"project";root.mkdir()
 for k,v in FILES.items():(root/k).write_bytes(v)
 (root/"qa_harness.gd").write_text('''extends SceneTree
func _initialize():
    var scene = load("res://Menu.tscn").instantiate()
    root.add_child(scene)
    print("FOUND=", scene.chosen() != null)
    quit(0)
''')
 env=dict(os.environ,HOME=d,XDG_CACHE_HOME=d,XDG_DATA_HOME=d,XDG_CONFIG_HOME=d)
 def run():return subprocess.run(["godot","--headless","--path",str(root),"--script","res://qa_harness.gd"],env=env,text=True,capture_output=True,timeout=25)
 before=run();print("BEFORE",before.returncode,before.stdout,before.stderr)
 assert "FOUND=false" in before.stdout and "PlayButon" in before.stderr
 mem=Memory(":memory:");state=gui.State(Workspace(root),mem,gui.PhotoOnlyModel())
 answer=state.action("chat_send",{"text":TASK})["answer"];print(answer)
 assert "Znalazłem brakującą" in answer
 key=next(iter(state.w.pending));print(state.action("apply",{"id":key})["answer"])
 assert (root/"Menu.gd").read_bytes()==EXPECTED and (root/"Menu.tscn").read_bytes()==SCENE
 after=run();print("AFTER",after.returncode,after.stdout,after.stderr)
 assert after.returncode==0 and "FOUND=true" in after.stdout and "PlayButon" not in after.stderr
 print("PASS actual trusted synthetic Godot missing static node path false -> true after approved one-literal change")
 mem.db.close()
