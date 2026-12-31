"""Actual Android SAF compact pixel difference comparison, exact old reports."""
import os,sys,time,json,re,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from image_diff_compact_fixture069 import files as make_files
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python/tests"))
from image_diff_reference069 import compare as reference
from image_palette055 import decode_opaque
from types import SimpleNamespace
from android_controls import adb,node,tap,dump,wait_for,capture,last_turn,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";dest="/sdcard/Documents/BobQA"
all_files,mask=make_files();files={n:all_files[n] for n in ("a.png","b.png","other.png","alpha.png")}
adb("shell","mkdir","-p",dest)
for name,body in files.items():
 p=OUT/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(body);adb("push",str(p),dest+"/"+name)
expected=reference(files["a.png"],files["b.png"])[1]
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
def send(q,answer,label,exact=False):
 send_exact(q);node(answer.split("\n")[0]);last_turn(answer,submitted=q,exact=exact);capture("imgdiffcompact069-"+label)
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
 send("Porownaj obrazy a.png i other.png","Nie potwierdziłem porównania obrazów","held")
 send("Porownaj obrazy a.png i alpha.png","Nie potwierdziłem porównania obrazów","alpha-held")
 send("Porownaj obrazy a.png i b.png",expected,"large",True)
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 history=json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
 row=history[-1];assert row["anchor"]["kind"]=="diff_png"
 name=row["image"];assert re.fullmatch(r"[a-zA-Z0-9._-]+",name)
 result=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert decode_opaque(result)==(1024,1024,mask)
 (OUT/"imgdiffcompact069-result.png").write_bytes(result)
 for name,body in files.items():assert adb("exec-out","cat",dest+"/"+name)==body
 print("PASS Android real SAF exact report and stored 1MP result pixels, shape/alpha held, sources unchanged")
finally:adb("shell","am","force-stop",pkg)
