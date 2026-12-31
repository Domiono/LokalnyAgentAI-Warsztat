"""Actual Godot engine proof ONLY on our synthetic floor scene."""
import os,sys,subprocess,tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from godot_mask_fixture067 import *
from agent import Workspace,Memory
import gui
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/"project";p.mkdir()
 for k,v in FILES.items():(p/k).write_bytes(v)
 (p/"project.godot").write_text("[application]\nconfig/name=\"QA only\"\n")
 (p/"qa_harness.gd").write_text('''extends SceneTree
func _initialize():
    call_deferred("run_test")
func run_test():
    var scene = load("res://arena.tscn").instantiate()
    root.add_child(scene)
    await physics_frame
    await physics_frame
    var player = scene.get_node("Gracz")
    var hit = player.move_and_collide(Vector2(0, 100))
    print("HIT=", hit != null, " Y=", player.position.y)
    quit(0)
''')
 env=dict(os.environ,HOME=d,XDG_CACHE_HOME=d,XDG_DATA_HOME=d,XDG_CONFIG_HOME=d)
 def run():return subprocess.run(["godot","--headless","--path",str(p),"--script","res://qa_harness.gd"],env=env,text=True,capture_output=True,timeout=25)
 before=run();print("BEFORE",before.returncode,before.stdout,before.stderr);assert "HIT=false" in before.stdout
 mem=Memory(":memory:");state=gui.State(Workspace(p),mem,gui.PhotoOnlyModel())
 answer=state.action("chat_send",{"text":TASK})["answer"];print(answer);assert "Potwierdziłem brak bitu" in answer
 key=next(iter(state.w.pending));print(state.action("apply",{"id":key})["answer"]);assert (p/"arena.tscn").read_bytes()==EXPECTED
 after=run();print("AFTER",after.returncode,after.stdout,after.stderr);assert after.returncode==0 and "HIT=true" in after.stdout
 print("PASS actual trusted synthetic Godot floor collision: hit false -> true after reviewed single mask bit; unrelated mask bits retained")
 mem.db.close()
