"""Actual disposable Android chat + local SAF; exact downloaded HTML bytes."""
import os,time,sys,json,re,xml.etree.ElementTree as ET,unicodedata,shlex
from pathlib import Path
from android_controls import adb,capture,last_turn,dump,node,tap,wait_for,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from draft_print_fixture069 import *
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def history():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def send(q,e,label,exact=False):
 typed=ascii_text(q);send_exact(typed);last_turn(e,submitted=typed,exact=exact);capture(label);return history()[-1]
def reveal_button():
 for attempt in range(12):
  root=ET.fromstring(dump())
  found=next((x for x in reversed(list(root.iter("node"))) if x.get("text")=="Zapisz dokument do druku (HTML)"),None)
  if found is not None:return found
  sv=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-40 if attempt<6 else b+40),str(x),str(b+40 if attempt<6 else d-40),"450");time.sleep(1)
 capture("draftprint069-button-missing");raise RuntimeError("No current printable document button")
def paths():
 return set(adb("shell","find /sdcard/Download /sdcard/Documents -name 'Bob-draftprint069-*.html' 2>/dev/null || true").decode().splitlines())
def save(row,body,title,label):
 before=paths();prefix="Bob-draftprint069-"+label;tap(reveal_button())
 field=lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None)
 filename=wait_for(field,timeout=30);name=prefix+".html" if filename.get("text","").endswith(".html") else prefix
 tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",shlex.quote(name))
 wait_for(lambda root:field(root) if field(root) is not None and field(root).get("text","")==name else None,timeout=15)
 save_node=wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30)
 capture(prefix+"-picker");tap(save_node)
 wait_for(lambda root:next((n for n in root.iter("node") if "Dokument HTML zapisany i potwierdzony bajtowo." in n.get("text","")),None),timeout=40)
 capture(prefix+"-saved")
 added=paths()-before;assert len(added)==1,added
 path=next(iter(added));target=OUT/(prefix+".html");adb("pull",path,str(target));raw=target.read_bytes()
 assert check(raw,body,title)==row["anchor"]["draft_print069"]["html_sha"]
 assert "draft_print069" not in history()[-1]["anchor"] and history()[-1]["anchor"]["draft_digest065"]==row["anchor"]["draft_digest065"]
 return path,raw
for i,(q,e) in enumerate(PRE):send(q,e,"draftprint069-pre-"+str(i),True)
held=send(MIXED,"Nie potwierdziłem aktualnej wersji","draftprint069-mixed");assert "draft_print069" not in held.get("anchor",{})
first=send(PRINT,"Przygotowałem dokument HTML do druku","draftprint069-first")
assert first["anchor"]["draft_print069"]["title"]==TITLE_ASCII
p1,b1=save(first,FULL,TITLE_ASCII,"first")
send(CHANGE,REVISED,"draftprint069-edit",True)
second=send(PRINT2,"Przygotowałem dokument HTML do druku","draftprint069-second")
p2,b2=save(second,REVISED,"","second");assert p1!=p2
# Recheck previous saved artifact after new version.
adb("pull",p1,str(OUT/"draftprint069-first-rechecked.html"));assert (OUT/"draftprint069-first-rechecked.html").read_bytes()==b1
send(PRINT2,"Przygotowałem dokument HTML do druku","draftprint069-cancel-start");before=paths();tap(reveal_button())
wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None),timeout=30)
for attempt in range(3):
 root=ET.fromstring(dump())
 if not any(n.get("package","").endswith("documentsui") for n in root.iter("node")):break
 adb("shell","input","keyevent","4");time.sleep(1)
wait_for(lambda root:next((n for n in root.iter("node") if "Anulowano zapis dokumentu" in n.get("text","")),None),timeout=30)
assert paths()==before
send("Cofnij zmianę tekstu",FULL,"draftprint069-undo",True)
print("PASS Android actual printable document SAF exact bytes, first and revised, old preserved, cancel and undo",flush=True)
