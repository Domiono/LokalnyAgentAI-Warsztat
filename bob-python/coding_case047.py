"""One disposable, read-only diagnosis exercise with actual local Qwen Coder."""
import json, tempfile, hashlib, difflib, re
from pathlib import Path
from agent import Agent, Workspace, Memory, LocalModel
from chat_agent import intent
from diagnosis import diagnose
TASK="Po puszczeniu gazu auto dalej jedzie. Znajdź w tej próbce przyczynę i pokaż poprawkę, nic jeszcze nie zapisuj."
SOURCE="""extends RefCounted

func step_speed(speed: float, throttle: float, delta: float) -> float:
    if throttle != 0.0:
        speed = clampf(speed + throttle * 5.0 * delta, -20.0, 20.0)
    else:
        speed = speed # bug, stays same
    return speed
"""
DECOY="""extends RefCounted

func format_speed(speed: float) -> String:
    return str(roundi(speed)) + " km/h"
"""
def main():
    report={"task":TASK,"intent":intent(TASK),"result":"failed"}
    out=Path("../result");out.mkdir(exist_ok=True)
    try:
        assert report["intent"]=="diagnosis",report
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            original=root/"vehicle_controller.gd";original.write_text(SOURCE)
            decoy=root/"speed_display.gd";decoy.write_text(DECOY)
            w=Workspace(root);a=Agent(w,Memory(":memory:"),LocalModel(8080),network=False)
            msg,detail=diagnose(a,TASK)
            report.update(answer=msg,detail=detail,original_unchanged=original.read_text()==SOURCE,decoy_unchanged=decoy.read_text()==DECOY)
            assert report["original_unchanged"] and report["decoy_unchanged"]
            assert detail and detail["path"]=="vehicle_controller.gd",report
            assert len(w.pending)==1
            patch=w.pending[detail["proposal"]]["text"]
            report["diff"]="".join(difflib.unified_diff(SOURCE.splitlines(keepends=True),patch.splitlines(keepends=True),fromfile="before.gd",tofile="after.gd"))
            report["proposed_source"]=patch
            # This is only an evidence gate, not permission to execute general generated code.
            before=SOURCE.splitlines();after=patch.splitlines()
            assert len(after)==len(before) and after[:6]==before[:6] and after[7:]==before[7:],report
            expr=re.fullmatch(r"    +speed\s*=\s*move_toward\(\s*speed\s*,\s*0(?:\.0)?\s*,\s*([0-9]+(?:\.[0-9]+)?)\s*\*\s*delta\s*\)\s*(?:#.*)?",after[6])
            assert expr and 0<float(expr[1])<=20,report
            report["restricted_patch"]=True
            report["result"]="pass"
    finally:
        (out/"coding-case047.json").write_text(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
