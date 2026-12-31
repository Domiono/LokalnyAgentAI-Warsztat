"""Actual Android chat/lifecycle; synthetic clock/LLM with real sleep process."""
import os,time,shlex
from android_controls import adb,capture,wait_for,node,tap
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):return adb("shell","run-as",pkg,*args)
def clock(ms):
    assert isinstance(ms,int) and ms>=0
    private("sh","-c",shlex.quote("printf %d "+str(ms)+" > files/qa-foregroundidle-clock-new && mv files/qa-foregroundidle-clock-new files/qa-foregroundidle-clock"))
def log():
    return adb("logcat","-d","-s","BobIdleQA:I").decode()
def await_log(text,timeout=25):
    until=time.monotonic()+timeout
    while time.monotonic()<until:
        if text in log():return
        time.sleep(.2)
    raise AssertionError("Missing "+text)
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
        except Exception:capture("foregroundidle-input-retry"+str(i))
    raise RuntimeError("Unable to enter exact request on emulator")

adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("touch","files/qa-foregroundidle")
private("rm","-f","files/qa-foregroundidle-finish")
clock(0)
adb("logcat","-c")
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(7)
await_log("fixture-start live=true")
clock(179000)
send("Czesc co slychac?")
await_log("completion-start live=true")
clock(180000)
await_log("tick busy=true live=true delay=5000 now=180000")
assert "release confirmed" not in log()
private("touch","files/qa-foregroundidle-finish")
await_log("completion-end live=true now=180000")
node("QA odpowiedź rozmowy 065.")
capture("foregroundidle065-inference-finished")
clock(359999)
send("Przelicz 200 bar na MPa")
node("200 bar = 20 MPa")
assert "release confirmed" not in log()
clock(360000)
await_log("release confirmed true")
node("Model zwolniony z RAM-u")
capture("foregroundidle065-released")
send("Czesc co slychac?")
await_log("resume-start live=true")
await_log("completion-end live=true now=360000")
node("QA odpowiedź rozmowy 065.")
capture("foregroundidle065-resumed")
assert log().count("resume-start live=true")==1
clock(540000)
until=time.monotonic()+20
while log().count("release confirmed true")<2 and time.monotonic()<until:time.sleep(.2)
assert log().count("release confirmed true")==2
print("PASS Android actual chat: foreground idle never stopped active inference, 180s after completion released actual child, next request resumed once; offline calculation did not refresh idle")
private("rm","-f","files/qa-foregroundidle","files/qa-foregroundidle-clock","files/qa-foregroundidle-finish")
adb("shell","am","force-stop",pkg)
