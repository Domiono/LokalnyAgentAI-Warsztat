"""Native WebView app fixture; must be exercised on disposable emulator in CI.
No direct JS injection; actual accessibility fields + visible result.
"""
import os,sys,time,shlex,re,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,tap,wait_for,capture,dump,OUT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from flow_program_fixture070 import TRIP
from flow_program070 import package_for
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg=package_for(TRIP);apk=Path(os.environ["BOB_FLOW_QA_DIR"])/"flow-trip.apk"
assert b"Success" in adb("install",str(apk),timeout=120)
def launch():adb("shell","am","start","-W","-n",pkg+"/pl.bob.flow.FlowActivity")
def nodes():return [n for n in ET.fromstring(dump()).iter("node") if n.get("package")==pkg]
def match(id,label):
 return next((n for n in nodes() if n.get("class")=="android.widget.EditText" and (n.get("resource-id") in (id,pkg+":id/"+id) or n.get("content-desc")==label or n.get("text")==label)),None)
def scroll():
 root=next((n for n in nodes() if n.get("class")=="android.webkit.WebView"),None);assert root is not None
 x1,y1,x2,y2=map(int,re.findall(r"\d+",root.get("bounds","")));assert x2>x1 and y2-y1>150
 x=(x1+x2)//2;adb("shell","input","swipe",str(x),str(y2-40),str(x),str(y1+40),"450");time.sleep(.4)
def find(id,label):
 for _ in range(5):
  n=match(id,label)
  if n is not None:return n
  scroll()
 capture("flow-field-missing-"+id);raise AssertionError(label)
def fill(id,label,value):
 f=find(id,label);tap(f);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(value))
 # Validate actual focused edit value before leaving.
 wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.EditText" and n.get("focused")=="true" and n.get("text")==value),None))
 adb("shell","input","keyevent","4");time.sleep(.3)
def seen(text):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and text==n.get("text","")),None))
try:
 launch();seen("Plan wydatków wyjazdu")
 # Generated inputs follow actual compiled DAG topological order, not original
 # request order. Keep progressive scrolling aligned with rendered field order.
 from flow_graph070 import compile_goal
 supplied={"people":"4","food":"35.5","travel":"200","reserve":"20","budget":"400"}
 fields=[n for n in compile_goal(TRIP)["nodes"] if n["op"]=="number"]
 assert {n["id"] for n in fields}==set(supplied)
 for n in fields:fill(n["id"],n["label"],supplied[n["id"]])
 for _ in range(5):
  button=next((n for n in nodes() if n.get("text","").casefold()=="oblicz"),None)
  if button is not None:break
  scroll()
 assert button is not None;tap(button)
 wanted={"Ocena: W budżecie","Razem: 362","Pozostało: 38"}
 found=set()
 for _ in range(6):
  texts={n.get("text","") for n in nodes()}
  for item in wanted:
   label,value=item.split(": ",1)
   if item in texts or (value in texts and any(x.strip() in (label,label+":") for x in texts)):found.add(item)
  if found==wanted:break
  scroll()
 assert found==wanted,found;capture("flow-trip-result")
 proof=adb("shell","dumpsys","package",pkg).decode()
 assert "android.permission.INTERNET" not in proof and "android.permission.WRITE_EXTERNAL_STORAGE" not in proof
 adb("shell","am","force-stop",pkg);launch();seen("Plan wydatków wyjazdu")
 # no persisted result/inputs: fresh launch text must not contain prior computed result.
 assert not any(n.get("text") in ("W budżecie","362","38") for n in nodes());capture("flow-trip-reopened")
 (OUT/"flow-apk-sha.txt").write_text(hashlib.sha256(apk.read_bytes()).hexdigest())
 print("PASS actual Android dataflow WebView inputs/result, no persisted data or network/storage permissions",flush=True)
finally:adb("uninstall",pkg)
