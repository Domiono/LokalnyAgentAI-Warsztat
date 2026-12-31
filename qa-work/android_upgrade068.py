"""Actual disposable Android emulator migration, no intermediate install."""
import os,time,re,shlex,json,sys,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,OUT,verify_project
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from migration_fixture068 import *
version=int(os.environ["BOB_BASELINE_VERSION"])
assert version in BASELINES and os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";activity=pkg+"/pl.localagent.ai.MainActivity"
def prefs():
 root=ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
 return {n.get("name"):n.text if n.tag=="string" else n.get("value") for n in root if n.get("name")}
def history():return json.loads(prefs().get("chat_history","[]"))
def snapshot():
 data=prefs();selected={k:data[k] for k in ("tree",)+keys(version)}
 rows=json.loads(data["chat_history"])
 assert selected["assistant_name"]=="Orion" and "zielone kubki" in selected["personal_memory"]
 assert selected["tree"].endswith("Documents%2FBobQA") or "BobQA" in selected["tree"]
 assert len(rows)>=2*len(seed(version))
 return selected,rows
def send_text(q):
 def field(r):return next((n for n in r.iter("node") if n.get("class")=="android.widget.EditText"),None)
 for attempt in range(4):
  edit=wait_for(field);tap(edit);time.sleep(.8)
  adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");time.sleep(.5)
  current=wait_for(field).get("text","")
  if current not in ("","Napisz wiadomość"):
   adb("shell","input","keyevent","123")
   for _ in range(len(current)+4):adb("shell","input","keyevent","67")
   time.sleep(.6)
  try:
   wait_for(lambda r: field(r) if field(r) is not None and field(r).get("text","") in ("","Napisz wiadomość") else None,timeout=8)
   for ch in q:
    adb("shell","input","text",shlex.quote("%s" if ch==" " else ch));time.sleep(.10)
   wait_for(lambda r:field(r) if field(r) is not None and field(r).get("text")==q else None,timeout=10)
   tap(node("↑"));return
  except Exception:capture("input-retry-"+str(attempt))
 raise RuntimeError("Could not verify exact entered request")
def reveal(text,older=False):
 # A catalog response can exceed the viewport: text is above its many action
 # buttons. Search the preferred direction first, then the opposite direction
 # once, but never accept a missing visible response.
 for direction in (older,not older):
  for _ in range(10):
   r=ET.fromstring(dump())
   found=next((n for n in reversed(list(r.iter("node"))) if n.get("package")==pkg and text in n.get("text","")),None)
   if found is not None:return found
   scroll=next(n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView" and n.get("package")==pkg)
   a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
   margin=min(90,max(25,(d-b)//5));start,end=(b+margin,d-margin) if direction else (d-margin,b+margin)
   adb("shell","input","swipe",str(x),str(start),str(x),str(end),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing visible response: "+text)
# ProjectTasks062 intentionally omits the private task body from chat history
# in both released 0.65 and 0.67. Only this exact synthetic seed is redacted;
# send_text still asserts the entire original input before submission.
REDACTED_TASK_INPUT="Dodaj zadanie do projektu: Popraw model drzewa"
def persisted_request(q):
 return "Dodaj zadanie do projektu" if q==REDACTED_TASK_INPUT else q
def assert_seed_task():
 data=prefs()
 project=hashlib.sha256(data["tree"].encode("utf-8")).hexdigest()
 assert json.loads(data["project_tasks062"])=={project:{"next":2,"rows":[[1,"Popraw model drzewa",False]]}},"Exact synthetic task body missing from private project state"
def send(q,expected,label):
 before=history()
 send_text(q)
 # Latest real persisted answer must be new; never accept an earlier repeated phrase.
 for _ in range(120):
  rows=history()
  if rows!=before and len(rows)==min(40,len(before)+2) and rows[:-2]==before[-38:] and rows[-2].get("role")=="user" and rows[-2].get("content")==persisted_request(q) and rows[-1].get("role")=="assistant" and expected in rows[-1].get("content",""):break
  time.sleep(1)
 else:capture("missing-new-answer-"+label);raise RuntimeError("No matching new persisted answer: "+q)
 if q==REDACTED_TASK_INPUT:assert_seed_task()
 # Explicit legacy catalogs render their long response above action buttons.
 reveal(expected,older=q.casefold().startswith("pokaz polecenia 0."));capture(label)
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,raw in FILES.items():
 f=OUT/name;f.write_bytes(raw);adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n",activity);time.sleep(6)
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
verify_project();capture("old-saf-grant")
for i,(q,expected) in enumerate(seed(version)):send(q,expected,f"old-seed-{i}")
def run_as(*a):return adb("shell","run-as",pkg,*a)
run_as("sh","-c","'printf QA_MODEL_MARKER > files/model.partial'")
marker=run_as("sha256sum","files/model.partial")
before=adb("shell","dumpsys","package",pkg).decode()
assert re.search(r"\bversionCode="+str(version)+r"\b",before)
old=snapshot();assert run_as("sha256sum","files/model.partial")==marker;capture("upgrade-old")
adb("shell","am","force-stop",pkg)
assert b"Success" in adb("install","-r","/tmp/QA-68.apk",timeout=120)
after=adb("shell","dumpsys","package",pkg).decode()
assert re.search(r"\bversionCode=68\b",after)
assert run_as("sha256sum","files/model.partial")==marker
adb("shell","am","start","-W","-n",activity);time.sleep(6)
verify_project();reveal("zielone kubki",older=True)
assert snapshot()==old,"Original private preferences/history/SAF scope changed on startup"
capture("upgrade-history")
for i,(q,expected) in enumerate(verify(version)):send(q,expected,f"new-verify-{i}")
after_keys,after_history=snapshot()
if version==67:
 assert_seed_task()
 assert after_keys["project_tasks062"]==old[0]["project_tasks062"] and after_keys["project_checkpoint062"]==old[0]["project_checkpoint062"]
assert after_history[:len(old[1])]==old[1]
assert after_keys["tree"]==old[0]["tree"] and after_keys["assistant_name"]==old[0]["assistant_name"] and after_keys["personal_memory"]==old[0]["personal_memory"]
for name,raw in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==raw
assert run_as("sha256sum","files/model.partial")==marker
f=OUT/GOAL_FILE;f.write_bytes(GOAL_BYTES);adb("push",str(f),"/sdcard/Documents/BobQA/"+GOAL_FILE)
send(GOAL_REQUEST,GOAL_EXPECTED,"new-goal")
goal_saved=goal_checkpoint(prefs());after_goal=snapshot()
adb("shell","am","force-stop",pkg)
adb("shell","am","start","-W","-n",activity);time.sleep(6)
verify_project()
assert snapshot()==after_goal and goal_checkpoint(prefs())==goal_saved,"Local checkpoint/history changed on restart"
send("Wznow plan",GOAL_EXPECTED,"new-goal-restored")
assert snapshot()[1][:-2]==after_goal[1][-38:]
assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+GOAL_FILE)==GOAL_BYTES
for name,raw in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==raw
assert run_as("sha256sum","files/model.partial")==marker
print("PASS actual Android 0.68 local goal checkpoint exact on restart; restored report",flush=True)
(OUT/"version-proof.txt").write_text(f"0.{version} versionCode={version} -> 0.68 versionCode=68 direct same ephemeral QA signature. Persisted exact old selected prefs, SAF grant and chat history; synthetic partial-model marker, not actual weights.",encoding="utf-8")
print(f"PASS actual Android direct 0.{version}->0.68 upgrade; exact old selected prefs/history and SAF grant, synthetic partial model marker and project bytes preserved; new tools/catalog. No inference.",flush=True)
