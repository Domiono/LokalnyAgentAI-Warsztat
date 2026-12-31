"""Actual Android SAF row-only PBR and alpha analytics, exact old reports."""
import os,sys,time,json,re,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from pbr_audit_rows_fixture069 import files as make_files
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python/tests"))
from pbr_audit_reference069 import run as old_audit
from png_audit_reference069 import report as old_alpha
from types import SimpleNamespace
from android_controls import adb,node,tap,dump,wait_for,capture,last_turn,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";dest="/sdcard/Documents/BobQA"
files=make_files()
adb("shell","mkdir","-p",dest)
for name,body in files.items():
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);adb("shell","mkdir","-p",dest+"/"+str(Path(name).parent));adb("push",str(p),dest+"/"+name)
expected=old_audit(SimpleNamespace(root=OUT),"material");small=old_audit(SimpleNamespace(root=OUT),"small");alpha=old_alpha(files["material/basecolor.png"])
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
def send(q,answer,label,exact=False):
 send_exact(q);node(answer.split("\n")[0]);last_turn(answer,submitted=q,exact=exact);capture("pbrauditrows069-"+label)
try:
 for _ in range(4):
  if any("documentsui" in n.get("package","") for n in ET.fromstring(dump()).iter("node")):break
  tap(node("Projekt:"));time.sleep(2)
 def location(root):
  rows=[n for n in root.iter("node") if "documentsui" in n.get("package","")]
  for n in rows:
   if n.get("resource-id","").endswith(":id/breadcrumb_text") and n.get("text")=="BobQA":return ("ready",n)
  for label in ("BobQA","Documents"):
   for n in rows:
    if n.get("resource-id")=="android:id/title" and n.get("text")==label and n.get("enabled")=="true":return (label,n)
 for _ in range(3):
  where,n=wait_for(location)
  if where=="ready":break
  tap(n);time.sleep(2)
 else:raise AssertionError("Synthetic BobQA folder missing")
 tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("resource-id")=="android:id/button1" and n.get("text","").casefold()=="use this folder" and n.get("enabled")=="true"),None)))
 tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").casefold()=="allow" and n.get("enabled")=="true"),None)));node("Projekt: BobQA")
 send("Sprawdz material PBR w folderze material",expected,"large",True)
 send("Sprawdz material PBR w folderze small",small,"small",True)
 send("Sprawdz przezroczystosc obrazu w pliku material/basecolor.png",alpha,"alpha",True)
 send("Sprawdz material PBR w folderze broken","Nie potwierdziłem kompletu map","held")
 for name,body in files.items():assert adb("exec-out","cat",dest+"/"+name)==body
 print("PASS Android actual SAF 4 large PBR maps exact old metrics, mixed channels/alpha exact, corrupt map held, all sources unchanged")
finally:adb("shell","am","force-stop",pkg)
