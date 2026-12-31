"""Faster emulator-only actual text entry with exact UI proof before submission.
Never bypass the real input field. If chunked key injection changes a character,
clear it and use the validated per-character fallback.
"""
import shlex,time
from android_controls import adb,capture,wait_for,node,tap
def send_exact(q):
    assert adb("get-serialno").startswith(b"emulator-")
    assert "\n" not in q and "\r" not in q and q.isascii()
    def field(r):
        return next((n for n in r.iter("node") if n.get("class")=="android.widget.EditText"),None)
    def is_value(r,v):
        n=field(r)
        return n if n is not None and n.get("text","")==v else None
    def clear():
        edit=wait_for(field);tap(edit);time.sleep(.4)
        adb("shell","input","keycombination","113","29")
        adb("shell","input","keyevent","67");time.sleep(.4)
        current=wait_for(field).get("text","")
        if current not in ("","Napisz wiadomość"):
            adb("shell","input","keyevent","123")
            for _ in range(len(current)+4):adb("shell","input","keyevent","67")
            time.sleep(.5)
        wait_for(lambda r: field(r) if field(r) is not None and field(r).get("text","") in ("","Napisz wiadomość") else None,timeout=8)
    for attempt in range(4):
        try:
            clear()
            if attempt==0 and "%s" not in q:
                for start in range(0,len(q),16):
                    adb("shell","input","text",shlex.quote(q[start:start+16].replace(" ","%s")))
                    time.sleep(.2)
            else:
                for char in q:
                    adb("shell","input","text",shlex.quote("%s" if char==" " else char))
                    time.sleep(.10)
            wait_for(lambda r:is_value(r,q),timeout=10)
            tap(node("↑"))
            print("actual input exact; "+("chunked" if attempt==0 else "fallback"),flush=True)
            return
        except Exception:
            capture("input_retry_"+str(attempt))
    raise RuntimeError("Unable to enter exact request on emulator")
