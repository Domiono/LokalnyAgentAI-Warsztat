"""Actual chat rows, view object identity and complex-action fallback."""
import os,time,shlex,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,node,tap,wait_for,last_turn
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):return adb("shell","run-as",pkg,*args)
def traces():return adb("logcat","-d","-s","BobReuseQA:I").decode()
def await_pattern(pattern,after=0,timeout=40,count=1):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        raw=traces()
        if len(re.findall(pattern,raw[after:]))>=count:return len(raw)
        time.sleep(.2)
    raise AssertionError(f"Missing {pattern}, count {count}: {traces()}")
def history():
    raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
    return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def send(text):
    def field(r):return next((n for n in r.iter("node") if n.get("class")=="android.widget.EditText"),None)
    for i in range(4):
        edit=wait_for(field);tap(edit);time.sleep(.8)
        adb("shell","input","keycombination","113","29")
        adb("shell","input","keyevent","67");time.sleep(.5)
        current=wait_for(field).get("text","")
        if current not in ("","Napisz wiadomość"):
            adb("shell","input","keyevent","123")
            for _ in range(len(current)+4):adb("shell","input","keyevent","67")
            time.sleep(.5)
        try:
            wait_for(lambda r: field(r) if field(r) is not None and field(r).get("text","") in ("","Napisz wiadomość") else None,timeout=8)
            for c in text:
                adb("shell","input","text",shlex.quote("%s" if c==" " else c));time.sleep(.1)
            wait_for(lambda r:field(r) if field(r) is not None and field(r).get("text")==text else None,timeout=10)
            tap(node("↑"));return
        except Exception:capture("chatreuse-input-retry"+str(i))
    raise RuntimeError("Unable to enter exact request on emulator")

adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("touch","files/qa-chatreuse")
private("rm","-f","files/qa-reuse-seeded")
adb("logcat","-c")
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
await_pattern(r"full children=24 catalogLatest=0 catalogPrior=0")
initial=history();assert len(initial)==24
before=len(traces())
# RAM measurement is a deterministic real tool that returns two plain rows.
# Unit conversion retains an everyday059 anchor and therefore must fall back.
send("ile ram zuzywa bob")
node("Rzeczywisty odczyt RAM")
await_pattern(r"reuse kept=23 drop=1 children=24",before,count=2)
assert "full children" not in traces()[before:]
plain=history()
assert plain[:24]==initial and len(plain)==26
assert all(set(row)=={"role","content"} for row in plain[-2:])
capture("chatreuse065-plain")
before=len(traces())
send("Przelicz 200 bar na MPa")
node("200 bar = 20 MPa")
await_pattern(r"full children=24 catalogLatest=0 catalogPrior=0",before)
trace=traces()[before:]
assert len(re.findall(r"reuse kept=23 drop=1 children=24",trace))==1
assert len(re.findall(r"full children=",trace))==1
conversion=history()
assert conversion[:26]==plain and len(conversion)==28
assert conversion[-1]["anchor"]["kind"]=="everyday059"
capture("chatreuse065-conversion-anchor")
before=len(traces())
send("Pokaz polecenia 0.64")
node("Wybierz temat")
await_pattern(r"full children=24 catalogLatest=[1-9][0-9]* catalogPrior=0",before)
assert history()[-1]["anchor"]["kind"]=="tool_catalog058"
capture("chatreuse065-catalog")
before=len(traces())
send("Przelicz 100 bar na MPa")
node("100 bar = 10 MPa")
await_pattern(r"full children=24 catalogLatest=0 catalogPrior=0",before,count=2)
assert "reuse kept=" not in traces()[before:]
final=history();assert final[:24]==initial and len(final)==32
capture("chatreuse065-context-fallback")
print("PASS Android actual chat: two ordinary appends reused 23/24 real View objects each; actual conversion anchor forced a full row render; anchored catalog UI fallback removed stale controls, exact saved history preserved")
private("rm","-f","files/qa-chatreuse","files/qa-reuse-seeded")
