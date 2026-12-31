"""QA-only process and Activity evidence. Never re-launch on failure."""
import os,time
from pathlib import Path
from android_controls import adb,capture,node
from android_input065 import send_exact
PKG="pl.localagent.ai.bob"
OUT=Path("result")
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
def evidence(stage):
    OUT.mkdir(exist_ok=True)
    for label,args in (
        ("crash",("logcat","-b","crash","-d","-v","threadtime")),
        ("events",("logcat","-b","events","-d","-v","threadtime")),
        ("main",("logcat","-b","main","-b","system","-d","-v","threadtime")),
        ("activity",("shell","dumpsys","activity","activities")),
        ("exitinfo",("shell","dumpsys","activity","exit-info",PKG)),
        ("pid",("shell","ps","-A")),
    ):
        try:(OUT/(stage+"-"+label+".txt")).write_bytes(adb(*args,timeout=20))
        except Exception as e:(OUT/(stage+"-"+label+".txt")).write_text(str(e))
    try:capture(stage)
    except Exception:pass
def pid():
    try:return adb("shell","pidof",PKG,timeout=10).strip()
    except Exception:return b""
def check_alive(expected,stage):
    observed=pid()
    if not observed or observed!=expected:
        evidence(stage+"-process-lost")
        raise AssertionError(f"Android app process lost/restarted during {stage}: expected {expected!r}, observed {observed!r}")
def start():
    state=adb("shell","am","start","-W","-n",PKG+"/pl.localagent.ai.MainActivity")
    (OUT/"am-start.txt").write_bytes(state)
    assert b"Status: ok" in state
    time.sleep(3)
    p=pid()
    if not p:
        evidence("startup-process-lost");raise AssertionError("Android app lost immediately after launch")
    node("Bob AI")
    check_alive(p,"startup")
    return p
def submit(value,expected):
    check_alive(expected,"before-submit")
    send_exact(value)
    time.sleep(.4)
    check_alive(expected,"after-submit")
