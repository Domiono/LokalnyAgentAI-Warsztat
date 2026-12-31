"""Actual Godot engine proof ONLY for owned synthetic fixture, no user's project."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python/tests"))
from godot_signal_fixture066 import *
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 root=Path(d)/"project";root.mkdir()
 for k,v in FILES.items():(root/k).write_bytes(v)
 (root/"qa_harness.gd").write_text('''extends SceneTree
func _initialize():
    var scene = load("res://Menu.tscn").instantiate()
    root.add_child(scene)
    scene.get_node("Play").pressed.emit()
    print("CALLS=", scene.calls)
    quit(0)
''')
 env=dict(os.environ, HOME=d,XDG_CACHE_HOME=d,XDG_DATA_HOME=d,XDG_CONFIG_HOME=d)
 def run():
  return subprocess.run(["godot","--headless","--path",str(root),"--script","res://qa_harness.gd"],env=env,text=True,capture_output=True,timeout=25)
 before=run();print("BEFORE",before.returncode,before.stdout,before.stderr)
 assert before.returncode==0 and "CALLS=0" in before.stdout
 mem=Memory(":memory:");state=gui.State(Workspace(root),mem,gui.PhotoOnlyModel())
 a=state.action("chat_send",{"text":TASK})["answer"];print(a)
 assert "Znalazłem przerwane" in a
 key=next(iter(state.w.pending));print(state.action("apply",{"id":key})["answer"])
 assert (root/"Menu.tscn").read_bytes()==EXPECTED and (root/"Menu.gd").read_bytes()==SCRIPT
 after=run();print("AFTER",after.returncode,after.stdout,after.stderr)
 assert after.returncode==0 and "CALLS=1" in after.stdout and "_on_play_presed" not in after.stderr
 print("PASS real Godot synthetic scene, actual callback invoked 0 -> 1 after Bob's approved exact repair")
 mem.db.close()
