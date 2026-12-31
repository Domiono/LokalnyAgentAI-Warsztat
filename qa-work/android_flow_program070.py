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
def focus():
 state=adb("shell","dumpsys","activity","activities").decode("utf-8","replace")
 resumed=[x.strip() for x in state.splitlines() if "mResumedActivity:" in x or "topResumedActivity=" in x]
 return resumed
def foreground():
 until=time.monotonic()+8
 while time.monotonic()<until:
  rows=focus()
  if any(pkg+"/pl.bob.flow.FlowActivity" in row for row in rows):return
  time.sleep(.25)
 raise AssertionError("Generated Activity not resumed: "+str(rows))
def launch():
 result=adb("shell","am","start","-W","-n",pkg+"/pl.bob.flow.FlowActivity")
 (OUT/"flow-launch.txt").write_bytes(result[:8192])
 foreground()
def diagnostic(tag):
 # Capture before uninstall, even when the expected view is missing.
 try:capture(tag)
 except Exception as e:print("capture failed:",type(e).__name__,flush=True)
 for name,args,limit in [
  ("activities",("shell","dumpsys","activity","activities"),131072),
  ("window",("shell","dumpsys","window","windows"),131072),
  ("ime",("shell","dumpsys","input_method"),131072),
  ("logcat",("logcat","-d","-t","300","-s","AndroidRuntime:E","chromium:W","ActivityTaskManager:I"),65536)]:
  try:(OUT/(tag+"-"+name+".txt")).write_bytes(adb(*args)[-limit:])
  except Exception as e:print(name,"capture failed:",type(e).__name__,flush=True)
def observed(root):
 return [n for n in root.iter("node") if n.get("package")==pkg]
def page_tree():
 foreground()
 until=time.monotonic()+15
 while time.monotonic()<until:
  raw=dump();root=ET.fromstring(raw);app=observed(root)
  if app:
   (OUT/"flow-current.xml").write_text(raw,encoding="utf-8")
   return root
  time.sleep(.3)
 raise AssertionError("No accessible nodes from generated app")
def nodes():return observed(page_tree())
def named(n,id,label):
 return n.get("class")=="android.widget.EditText" and (n.get("resource-id") in (id,pkg+":id/"+id) or label in (n.get("content-desc"),n.get("text"),n.get("hint")))
def match(id,label):
 return next((n for n in nodes() if named(n,id,label)),None)
def bounds(n):
 values=re.findall(r"\d+",n.get("bounds",""))
 if len(values)!=4:return None
 x1,y1,x2,y2=map(int,values)
 return (x1,y1,x2,y2) if x2>x1 and y2-y1>150 else None
def scroll():
 root=page_tree();app=observed(root)
 # Prefer the actual accessible WebView. Some WebView versions expose a
 # virtual scrollable node instead; use only a proven app-owned scrollable
 # ancestor of an actual page element, never a guessed screen coordinate.
 web=[n for n in app if n.get("class")=="android.webkit.WebView" and bounds(n)]
 known={"Plan wydatków wyjazdu","Oblicz","OBLICZ","Budżet","Jedzenie na osobę","Osoby","Zapas","Przejazd razem","Razem:","Pozostało:","Ocena:"}
 def contains_page(n):
  return any(q.get("package")==pkg and (q.get("class")=="android.widget.EditText" or q.get("text","") in known or q.get("content-desc","") in known) for q in n.iter("node") if q is not n)
 alt=[n for n in app if n.get("scrollable")=="true" and bounds(n) and contains_page(n)]
 candidates=web or alt
 if not candidates:
  raise AssertionError("No observed app scroll container; classes="+str(sorted({n.get("class","") for n in app})))
 container=max(candidates,key=lambda n:(bounds(n)[2]-bounds(n)[0])*(bounds(n)[3]-bounds(n)[1]))
 x1,y1,x2,y2=bounds(container);x=(x1+x2)//2
 adb("shell","input","swipe",str(x),str(y2-40),str(x),str(y1+40),"450");time.sleep(.4)
 foreground()
def find(id,label):
 # Allow initial accessibility tree to populate before first scroll.
 for _ in range(5):
  until=time.monotonic()+5
  while time.monotonic()<until:
   n=match(id,label)
   if n is not None:return n
   time.sleep(.2)
  scroll()
 capture("flow-field-missing-"+id);raise AssertionError(label)
def fill(id,label,value):
 f=find(id,label);print("Found accessible field",id,f.get("class"),flush=True)
 tap(f);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(value))
 # Validate actual focused edit value before leaving.
 wait_for(lambda r:next((n for n in observed(r) if n.get("class")=="android.widget.EditText" and n.get("focused")=="true" and n.get("text")==value),None))
 capture("flow-field-"+id+"-typed")
 # Known API35 emulator with hardware keyboard can exit the entire Activity
 # if Back is sent while no software IME is visible (see apppreview064).
 ime=adb("shell","dumpsys","input_method")
 shown=bool(re.search(rb"\bmInputShown=true\b",ime))
 print("Verified",id,"IME visible:",shown,flush=True)
 if shown:
  adb("shell","input","keyevent","4");time.sleep(.6)
 foreground()
def seen(text):return wait_for(lambda r:next((n for n in observed(r) if text==n.get("text","")),None))
try:
 launch();seen("Plan wydatków wyjazdu");capture("flow-initial-content");foreground()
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
except BaseException:
 diagnostic("flow-failure");raise
finally:adb("uninstall",pkg)
