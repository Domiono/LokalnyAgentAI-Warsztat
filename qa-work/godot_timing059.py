"""Independent Godot oracle on generated, fixed examples only.

These scripts run only inside new temporary directories. The chat command
itself only reads project.godot and never launches a project or a game.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import godot_performance059 as g


def example(fps=0, ticks=90, steps=3, width=1280, height=720):
    return ("; controlled example\r\nconfig_version=5\r\n\r\n[application]\r\n"
            'config/name="FIXTURE_MARKER_GODOT;[physics]"\r\n'
            f"run/max_fps={fps} ; base\r\nrun/max_fps.mobile=30\r\nrun/max_fps.android=45\r\n"
            f"[display]\r\nwindow/size/viewport_width={width}\r\nwindow/size/viewport_height={height}\r\n"
            f"[physics]\r\ncommon/physics_ticks_per_second={ticks}\r\ncommon/max_physics_steps_per_frame={steps}").encode()


SCRIPT='''extends SceneTree
func _initialize():
    var keys = ["application/run/max_fps", "application/run/max_fps.mobile", "application/run/max_fps.android",
        "physics/common/physics_ticks_per_second", "physics/common/max_physics_steps_per_frame",
        "display/window/size/viewport_width", "display/window/size/viewport_height"]
    var result = {}
    for key in keys:
        result[key] = ProjectSettings.get_setting(key)
    print("BOB_TIMING ",JSON.stringify(result))
    quit()
'''


def verify(godot):
    total=0
    with tempfile.TemporaryDirectory() as td:
        folder=Path(td)
        (folder/"read.gd").write_text(SCRIPT,encoding="utf-8")
        for i in range(24):
            raw=example([0,24,30,45,60,90,120,144][i%8],
                        [30,60,90,120,240,480][i%6],1+i%9,800+16*i,450+9*i)
            config=folder/"project.godot"
            config.write_bytes(raw)
            rows,variants=g.declarations(raw.decode())
            output=subprocess.run([godot,"--headless","--path",td,"--script","read.gd"],
                                  cwd=td,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                  timeout=30,check=True)
            data=[json.loads(line.split(b" ",1)[1]) for line in output.stdout.splitlines() if line.startswith(b"BOB_TIMING ")]
            assert len(data)==1 and len(data[0])==7 and not variants,output.stdout[-500:]
            actual={key+("."+tag if tag else ""):v[0] for (key,tag),v in rows.items()}
            assert actual==data[0] and config.read_bytes()==raw,(actual,data)
            total+=len(actual)
    assert total==168
    print("PASS project settings: 24 synthetic fixtures and",total,"declarations matched native Godot")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--godot",required=True)
    verify(parser.parse_args().godot)
