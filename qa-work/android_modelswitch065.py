"""Actual Android model-choice dialogs and real process release on disposable QA only."""
import os,re,time,shlex,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):
    return adb("shell","run-as",pkg,*args)
def case_node(text,timeout=60):
    return wait_for(lambda r:next((n for n in r.iter("node") if text.casefold() in n.get("text","").casefold()),None),timeout=timeout)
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
        except Exception:capture("modelswitch-input-retry"+str(i))
    raise RuntimeError("Unable to enter exact request on emulator")
def selection():
    raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
    selected=ET.fromstring(raw).find("string[@name='selected_model']")
    assert selected is not None and selected.text=="bielik-15b-chat.gguf",raw
    files=private("ls","files")
    assert b"bielik-45b-q4-chat.gguf" not in files and b"model.partial" not in files,files

# No existing history or file is used. This scenario starts its own synthetic process.
adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("touch","files/qa-modelswitch")
adb("logcat","-c")
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
send("Wybierz polski model")
tap(case_node("Bielik 4,5B Q4"))
case_node("Za mało wolnego RAM-u")
case_node("5.00 GiB")
capture("modelswitch065-release-first")
selection()
tap(case_node("Zamknij inne aplikacje"))
# Post-release available RAM is initially enough; it drops while approval waits.
private("touch","files/qa-modelswitch-high")
send("Wybierz polski model")
tap(case_node("Bielik 4,5B Q4"))
case_node("Pobrać bezpłatny model")
capture("modelswitch065-confirm")
private("touch","files/qa-modelswitch-low")
tap(case_node("Pobierz i uruchom"))
case_node("Poprzedni wybór modelu zachowany")
capture("modelswitch065-recheck")
selection()
log=adb("logcat","-d","-s","BobSwitchQA:I").decode()
assert "fixture-start live=true" in log,log
assert "release confirmed true" in log,log
assert "ram live=false bytes=5368709120" in log,log
assert "ram live=false bytes=536870912" in log,log
assert "UNEXPECTED NETWORK ACCESS" not in log,log
print("PASS Android UI: actual synthetic process released first; 5 GiB blocked compact choice; delayed consent rechecked before network; no model selection/file changed",flush=True)
private("rm","-f","files/qa-modelswitch","files/qa-modelswitch-low","files/qa-modelswitch-high")
