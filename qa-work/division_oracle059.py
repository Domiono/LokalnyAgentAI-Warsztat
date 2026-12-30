"""Generate real tracebacks and exercise only fixed synthetic code in an isolated folder.

Never runs the selected project. The run step requires an exact byte-for-byte match with
the expected known fixture, checked independently of the generated repair.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import json

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from agent import Workspace
from division_trace059 import run,request

PY="def ratio(a, b):\n    return a / b\n"
GD="extends RefCounted\nfunc pieces(a: int, b: int) -> int:\n    return a / b\n"
TRIGGER="Odtworz blad z logu crash.txt"
PATCH="Napraw dzielenie przez zero z logu crash.txt, zwroc -1"
TEST_VALUES=[(a,b) for a in range(-18,19) for b in range(-9,10)]


def execute(command, home, *, expect_fail=False):
    env={**os.environ,"GODOT_SILENCE_ROOT_WARNING":"1","HOME":str(home),"USERPROFILE":str(home),
         "PYTHONUTF8":"1","NO_COLOR":"1","PYTHON_COLORS":"0","PYTHONDONTWRITEBYTECODE":"1"}
    result=subprocess.run(command,cwd=home,capture_output=True,timeout=60,env=env)
    if not expect_fail:
        assert result.returncode==0
        assert b"SCRIPT ERROR:" not in result.stderr+result.stdout
        assert b"Traceback" not in result.stderr
    return (result.stdout+result.stderr).decode("utf-8").replace("\r\n","\n")


def verify(home,language,godot):
    python=language=="py"
    path="ratio.py" if python else "cases.gd"
    before=PY if python else GD
    corrected=before.replace("return a / b","return -1 if b == 0 else a / b")
    source=home/path
    source.write_bytes(before.encode())
    if not python:
        (home/"project.godot").write_bytes(b'config_version=5\n[application]\nconfig/name="Test"\n')

    def attempt(args,expect_fail):
        if python:
            script="from ratio import ratio\nfor a,b in "+repr(args)+":\n    print('V',ratio(a,b))\n"
            f=home/"entry.py"
            f.write_bytes(script.encode())
            return execute([sys.executable,"-B",str(f)],home,expect_fail=expect_fail)
        script=("extends SceneTree\nfunc _initialize():\n"
                '    var demo = preload("res://cases.gd").new()\n'
                "    var values = "+repr([list(row) for row in args])+"\n"
                '    for row in values:\n        print("V ",demo.pieces(row[0], row[1]))\n    quit()\n')
        (home/"entry.gd").write_bytes(script.encode())
        return execute([godot,"--headless","--path",str(home),"--script","res://entry.gd"],home,expect_fail=expect_fail)
    log=attempt([(8,0)],True)
    assert ("ZeroDivisionError: " if python else "SCRIPT ERROR: Division by zero") in log
    (home/"crash.txt").write_bytes(log.encode())
    w=Workspace(str(home))
    assert "mianownik jest zerem" in run(w,request(TRIGGER)) and not w.pending
    assert "8/8" in run(w,request(PATCH))
    assert len(w.pending)==1
    key=next(iter(w.pending))
    assert w.pending[key]["text"]==corrected
    assert source.read_bytes()==before.encode()
    w.apply(key)
    assert source.read_bytes()==corrected.encode()
    after=attempt(TEST_VALUES,False)
    rows=[float(row[2:]) for row in after.splitlines() if row.startswith("V ")]
    assert len(rows)==len(TEST_VALUES)
    for result,(a,b) in zip(rows,TEST_VALUES):
        expected=-1 if not b else (a/b if python else int(a/b))
        assert result==expected,(language,a,b,expected,result)
    print("PASS actual",language,"trace, repair, native outputs",len(rows),flush=True)
    return len(rows)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--godot",default="godot")
    args=parser.parse_args()
    results={}
    for language in ("py","gd"):
        with tempfile.TemporaryDirectory() as directory:
            results[language]=verify(Path(directory),language,args.godot)
    path=Path("result")
    path.mkdir(exist_ok=True)
    (path/"division-oracle.json").write_text(json.dumps(results),encoding="utf-8")
