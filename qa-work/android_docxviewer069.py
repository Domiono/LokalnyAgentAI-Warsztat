"""Actual signed viewer on disposable emulator, through its real SAF picker."""
import os,sys,time,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,wait_for,capture,OUT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from docx_viewer_fixture069 import FILES,EXPECTED
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.bob.docxviewer"
apk=Path(os.environ["BOB_DOCX_QA_APK"])
assert b"Success" in adb("install",str(apk),timeout=120)
adb("shell","mkdir","-p","/sdcard/Download")
for n,raw in FILES.items():
 p=OUT/n;p.write_bytes(raw);adb("push",str(p),"/sdcard/Download/"+n)
 adb("shell","am","broadcast","-a","android.intent.action.MEDIA_SCANNER_SCAN_FILE","-d","file:///sdcard/Download/"+n)
adb("shell","am","start","-W","-n",pkg+"/.ViewerActivity")
def exact(root,txt,package=None):
 return next((n for n in root.iter("node") if n.get("class")=="android.widget.Button" and n.get("text","").casefold()==txt.casefold() and (package is None or n.get("package")==package)),None)
def choose(name):
 tap(wait_for(lambda r:exact(r,"Otwórz dokument DOCX",pkg)))
 # Browse Downloads via the ordinary system picker, never inject a URI into the app.
 def first(r):
  for n in r.iter("node"):
   if "documentsui" in n.get("package","") and n.get("text")==name and n.get("resource-id")=="android:id/title":return ("file",n)
   if "documentsui" in n.get("package","") and n.get("content-desc") in ("Show roots","Open navigation drawer"):return ("roots",n)
 mode,n=wait_for(first)
 if mode=="roots":
  tap(n);tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("text")=="Downloads"),None)))
 else:tap(n);return
 # API35 DocumentsUI defaults to large grid cards. The first actual run
 # showed 01-good.docx below the viewport: use its visible List view button.
 import re
 def listing(r):
  return next((x for x in r.iter("node") if "documentsui" in x.get("package","") and x.get("resource-id","").endswith(":id/dir_list")),None)
 wait_for(listing)
 tree=ET.fromstring(__import__("android_controls").dump())
 view=next((x for x in tree.iter("node") if "documentsui" in x.get("package","") and x.get("content-desc")=="List view"),None)
 if view is not None:
  tap(view);time.sleep(2)
 # Only the actual exact visible title authorizes launching a document. If
 # list/grid scroll is needed, move within observed picker bounds, not blindly.
 for direction in (1,-1):
  for _ in range(6):
   tree=ET.fromstring(__import__("android_controls").dump())
   target=next((x for x in tree.iter("node") if "documentsui" in x.get("package","") and x.get("resource-id")=="android:id/title" and x.get("text")==name),None)
   if target is not None:
    tap(target);return
   grid=listing(tree)
   if grid is None or grid.get("scrollable")!="true":break
   a,b,c,d=map(int,re.findall(r"\d+",grid.get("bounds","")))
   x=(a+c)//2;low=b+(d-b)//4;high=d-(d-b)//4
   start,end=(high,low) if direction==1 else (low,high)
   adb("shell","input","swipe",str(x),str(start),str(x),str(end),"500");time.sleep(1)
 capture("picker-title-missing-"+name.split(".")[0]);raise RuntimeError("Exact visible document title not found: "+name)
for n,raw in FILES.items():
 choose(n)
 status="DOCX odczytany lokalnie." if n.startswith("01") else "Nie udało się otworzyć:"
 wait_for(lambda r:next((x for x in r.iter("node") if x.get("package")==pkg and status in x.get("text","")),None))
 if n.startswith("01"):
  # XML attribute whitespace may be normalized by the platform; exact visible text words and order.
  got=wait_for(lambda r:next((x.get("text") for x in r.iter("node") if x.get("package")==pkg and "Próba 123 & kot" in x.get("text","")),None))
  assert got.split()==EXPECTED.split()
 else:
  assert wait_for(lambda r:any(x.get("package")==pkg and x.get("text","").startswith("Nie udało się otworzyć:") for x in r.iter("node")))
 capture(n.split(".")[0]);assert adb("exec-out","cat","/sdcard/Download/"+n)==raw
 print("PASS actual SAF open",n,flush=True)
proof=adb("shell","dumpsys","package",pkg).decode()
assert "android.permission.INTERNET" not in proof and "android.permission.WRITE_EXTERNAL_STORAGE" not in proof
(OUT/"viewer-apk-sha.txt").write_text(hashlib.sha256(apk.read_bytes()).hexdigest())
print("PASS generated APK real device viewer, valid text, four rejections, original bytes intact and no network/storage permission",flush=True)
