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
def rect(n,min_height=1):
 values=re.findall(r"\d+",n.get("bounds",""))
 if len(values)!=4:return None
 x1,y1,x2,y2=map(int,values)
 return (x1,y1,x2,y2) if x2>x1 and y2-y1>=min_height else None
def named(n,id,label):
 return n.get("package")==pkg and n.get("class")=="android.widget.EditText" and (n.get("resource-id") in (id,pkg+":id/"+id) or label in (n.get("content-desc"),n.get("text"),n.get("hint")))
def field_in(root,id,label):
 # On actual API35 WebView the aria-labelled edits have blank accessibility
 # id/description/text. Their observed native hierarchy is an exact TextView
 # label immediately followed by one EditText inside the same field parent.
 # Prefer explicit accessible identity, but require all observed evidence to
 # point to one exact edit; never select a field by guessed ordinal.
 web=[n for n in observed(root) if n.get("class")=="android.webkit.WebView"]
 app={q for w in web for q in w.iter("node") if q.get("package")==pkg}
 direct={n for n in app if named(n,id,label) and rect(n)}
 labels={n for n in app if n.get("class")=="android.widget.TextView" and n.get("text")==label}
 if len(labels)>1:raise AssertionError("Ambiguous exact field label: "+label)
 adjacent=set()
 for parent in app:
  children=[n for n in parent if n.tag=="node"]
  for i,node in enumerate(children[:-1]):
   if node not in labels:continue
   edit=children[i+1]
   if edit not in app or edit.get("class")!="android.widget.EditText" or sum(q.get("class")=="android.widget.EditText" for q in children)!=1:continue
   l=rect(node);e=rect(edit)
   if not l or not e:continue
   # Observed label must be above the edit with actual overlap, within the
   # same small layout (gap <= label height). Off-screen/zero bounds do not count.
   if not (l[3]<=e[1] and e[1]-l[3]<=l[3]-l[1] and max(l[0],e[0])<min(l[2],e[2])):continue
   # A conflicting explicit id/description is not an unlabeled field.
   if not named(edit,id,label) and any(edit.get(k,"") for k in ("resource-id","content-desc","hint")):continue
   adjacent.add(edit)
 candidates=direct|adjacent
 if len(candidates)>1:raise AssertionError("Ambiguous edit for exact label: "+label)
 return next(iter(candidates),None)
def match(id,label):return field_in(page_tree(),id,label)
def scroll_points(container):
 r=rect(container,150)
 if not r:raise AssertionError("Invalid scroll viewport")
 x1,y1,x2,y2=r;x=(x1+x2)//2;h=y2-y1
 # Use the inner 25%-75% of the *observed* content viewport. A prior
 # y=1880/1920 swipe crossed the Android gesture bar and went Home.
 return (x,y1+3*h//4,x,y1+h//4)
def scroll():
 root=page_tree();app=observed(root)
 known={"Plan wydatków wyjazdu","Oblicz","OBLICZ","Budżet","Jedzenie na osobę","Osoby","Zapas","Przejazd razem","Razem:","Pozostało:","Ocena:"}
 def contains_page(n):
  return any(q.get("package")==pkg and (q.get("class")=="android.widget.EditText" or q.get("text","") in known or q.get("content-desc","") in known) for q in n.iter("node") if q is not n)
 web=[n for n in app if n.get("class")=="android.webkit.WebView" and rect(n,150) and n.get("scrollable")=="true"]
 alt=[n for n in app if n.get("scrollable")=="true" and rect(n,150) and contains_page(n)]
 candidates=web or alt
 if not candidates:
  raise AssertionError("No observed app scroll container; classes="+str(sorted({n.get("class","") for n in app})))
 container=max(candidates,key=lambda n:(rect(n)[2]-rect(n)[0])*(rect(n)[3]-rect(n)[1]))
 points=scroll_points(container)
 print("Swipe inside observed scrollable viewport",container.get("bounds"),points,flush=True)
 adb("shell","input","swipe",*(str(x) for x in points),"450");time.sleep(.4)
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
  button=next((n for n in nodes() if n.get("class")=="android.widget.Button" and n.get("enabled")=="true" and n.get("text","").casefold()=="oblicz" and rect(n)),None)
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
