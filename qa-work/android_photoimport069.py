"""Actual Tools > SAF PNG import > local material pipeline, synthetic only."""
import os,random,hashlib,sys,time,json,tempfile,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from material_jobs import png_bytes
from android_controls import adb,node,tap,capture,dump,wait_for
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"; name="bob-photoimport069.png"; dest="/sdcard/Download/"+name
raw=png_bytes(1024,1024,random.Random(69).randbytes(1024*1024*3),3)
sha=hashlib.sha256(raw).hexdigest()
def visible(text,reverse=False):
 for attempt in range(35):
  rows=ET.fromstring(dump()).iter("node")
  found=next((x for x in rows if text in x.get("text","") or text in x.get("content-desc","")),None)
  if found is not None:return found
  sz=adb("shell","wm","size").decode().split()[-1];w,h=map(int,sz.split("x"))
  adb("shell","input","swipe",str(w//2),str(h//3 if reverse else h*4//5),str(w//2),str(h*4//5 if reverse else h//3),"450");time.sleep(.4)
 raise AssertionError("Tools control not visible: "+text)
with tempfile.TemporaryDirectory() as td:
 p=Path(td)/name;p.write_bytes(raw)
 adb("push",str(p),dest)
 adb("shell","am","broadcast","-a","android.intent.action.MEDIA_SCANNER_SCAN_FILE","-d","file://"+dest)
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
 try:
  tap(node("Narzędzia i ustawienia"));tap(visible("Wybierz PNG i przygotuj teksturę"))
  # Real DocumentsUI browser. Open Downloads if file not yet visible.
  root=ET.fromstring(dump());matches=[x for x in root.iter("node") if name in x.get("text","")]
  if not matches:
   tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("content-desc") in ("Show roots","Open navigation drawer")),None)));tap(node("Downloads"))
  tap(node(name));node("Przetworzyć wybrany PNG?")
  # Native AlertDialog applies all-caps to its positive button. Identify the
  # actual enabled button of Bob's displayed modal, not a generic match.
  tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("resource-id")=="android:id/button1" and n.get("text","").casefold()=="generuj" and n.get("enabled")=="true" and n.get("clickable")=="true"),None)))
  until=time.monotonic()+120
  while time.monotonic()<until:
   try:
    prefs=ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
    if prefs.find("string[@name='last_material_id']") is not None:break
   except Exception:pass
   time.sleep(.5)
  else:raise AssertionError("Material output not created")
  visible("Materiał z PNG: cztery mapy",reverse=True)
  prefs=ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
  job=prefs.find("string[@name='last_material_id']").text
  assert job and len(job)==36
  maps={n:adb("exec-out","run-as",pkg,"cat","files/material-jobs/"+job+"/"+n) for n in ("basecolor.png","normal.png","roughness.png","height.png","report.json")}
  report=json.loads(maps["report.json"]);assert report["source_sha256"]==sha and report["source_dimensions"]==[1024,1024]
  for n,b in maps.items():
   if n.endswith(".png"):assert b[:8]==b"\x89PNG\r\n\x1a\n"
  assert adb("exec-out","cat",dest)==raw
  assert b"bob-png-source-069-" not in adb("shell","run-as",pkg,"ls","cache")
  capture("photoimport069-complete")
  print("PASS actual Android UI source SHA, original unchanged, four maps, snapshot removed, report",report)
 finally:
  adb("shell","am","force-stop",pkg);adb("shell","rm","-f",dest)
