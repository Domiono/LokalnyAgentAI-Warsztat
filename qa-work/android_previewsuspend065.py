"""Actual chat/tab/background lifecycle with disposable synthetic PNGs."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from android_controls import adb,capture,node,tap
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):return adb("shell","run-as",pkg,*args)
def traces():return adb("logcat","-d","-s","BobPreviewQA:I").decode()
def await_event(event,op,df,decoded,after=0,timeout=40):
    until=time.monotonic()+timeout
    pat=re.compile(fr"{event} cache=(\d+) open={op} deferred={df} attached={op}(?:\s|$)")
    while time.monotonic()<until:
        raw=traces()
        for match in pat.finditer(raw[after:]):
            if (int(match[1])>0)==decoded:return len(raw)
        time.sleep(.2)
    raise AssertionError(f"Missing event {event} open={op} deferred={df}, logs={traces()}")
def original_images():
    raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
    history=json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
    names=[r.get("image") for r in history if r.get("image")]
    assert len(names)==4 and len(set(names))==4
    for name in names:
        assert re.fullmatch(r"[a-f0-9]{64}\.png",name)
        body=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
        assert hashlib.sha256(body).hexdigest()+".png"==name
    return names,history

adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("touch","files/qa-previewsuspend")
private("rm","-f","files/qa-preview-seeded","files/qa-preview-hidden-added","files/qa-preview-low")
adb("logcat","-c")
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
await_event("render",4,0,True)
names,initial=original_images()
capture("previewsuspend065-visible")
before=len(traces())
tap(node("Narzędzia i ustawienia"))
await_event("suspend",0,4,False,before)
await_event("render",0,4,False,before)  # real chat update while hidden
capture("previewsuspend065-hidden")
before=len(traces())
tap(node("Czat"))
await_event("resume",4,0,True,before)
capture("previewsuspend065-resume")
before=len(traces())
tap(node("Przeglądarka Boba"))
await_event("suspend",0,4,False,before)
private("touch","files/qa-preview-low")
before=len(traces())
tap(node("Czat"))
await_event("resume",0,4,False,before)  # low system memory: don't reopen automatically
capture("previewsuspend065-low")
private("rm","-f","files/qa-preview-low")
tap(node("Narzędzia i ustawienia"))
before=len(traces());tap(node("Czat"))
await_event("resume",4,0,True,before)
before=len(traces())
adb("shell","input","keyevent","KEYCODE_HOME")
await_event("suspend",0,4,False,before)
before=len(traces())
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity")
await_event("resume",4,0,True,before)
capture("previewsuspend065-foreground")
after,final=original_images()
assert after==names and final[:len(initial)]==initial and len(final)==len(initial)+1
assert final[-1]["content"]=="QA wynik podczas ukrytego czatu"
print("PASS Android actual chat: hidden tools/browser/background bitmaps suspended to zero cache and views, hidden render deferred, low-RAM resume held, original histories and PNG SHAs preserved")
private("rm","-f","files/qa-previewsuspend","files/qa-preview-seeded","files/qa-preview-hidden-added","files/qa-preview-low")
