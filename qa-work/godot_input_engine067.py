"""Actual Godot engine proof solely on synthetic config and harness."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from godot_input_fixture067 import *
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"project";p.mkdir()
 for k,v in FILES.items():(p/k).write_bytes(v)
 (p/"qa_harness.gd").write_text('''extends SceneTree
func _initialize():
    var press = InputEventKey.new()
    press.physical_keycode = KEY_SPACE
    var e = InputMap.action_get_events("jump")
    print("MATCH=", InputMap.action_has_event("jump", press), " LENGTH=", e.size())
    quit(0)
''')
 env=dict(os.environ,HOME=d,XDG_CACHE_HOME=d,XDG_DATA_HOME=d,XDG_CONFIG_HOME=d)
 def run():return subprocess.run(["godot","--headless","--path",str(p),"--script","res://qa_harness.gd"],env=env,text=True,capture_output=True,timeout=25)
 before=run();print("BEFORE",before.returncode,before.stdout,before.stderr);assert "MATCH=false LENGTH=0" in before.stdout
 mem=Memory(":memory:");state=gui.State(Workspace(p),mem,gui.PhotoOnlyModel())
 answer=state.action("chat_send",{"text":TASK})["answer"];print(answer);assert "Przygotowałem przypisanie" in answer
 key=next(iter(state.w.pending));print(state.action("apply",{"id":key})["answer"]);assert (p/"project.godot").read_bytes()==EXPECTED and (p/"Player.gd").read_bytes()==CODE
 after=run();print("AFTER",after.returncode,after.stdout,after.stderr);assert "MATCH=true LENGTH=1" in after.stdout
 print("PASS actual trusted Godot mapping: event absent -> physical Space matches, one reviewed mapping edit and other action retained")
 mem.db.close()
