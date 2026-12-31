"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from goal_report_fixture068 import FILES,PRE,PARTIAL,check_doc
import unicodedata
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for _ in range(10):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label,preview=True):
 typed=ascii_text(q);assert typed and typed.isascii()
 send_text(typed);reveal(expected);last_turn(expected,submitted=typed);capture(label)
 row=history()[-1]
 if preview:
  assert row.get("anchor",{}).get("kind")=="local_blender",row
  image=row.get("image","");assert re.fullmatch(r"[a-zA-Z0-9._-]+",image),row
  png=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+image)
  assert png.startswith(b"\x89PNG\r\n\x1a\n") and len(png)>1000
  (OUT/(label+"-preview.png")).write_bytes(png)
  return row["anchor"]["recipe"]
 return row
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def checkpoint():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='local_goal_checkpoint068']").text)

def report_button():
 for _ in range(10):
  root=ET.fromstring(dump());found=next((n for n in reversed(list(root.iter("node"))) if n.get("text")=="Zapisz raport lokalny (HTML)"),None)
  if found is not None:return found
  sv=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
 capture("report-button-missing");raise RuntimeError("Report button missing")
def export(row,partial):
 prefix="Bob-goalreport068-"+("partial" if partial else "full")
 tap(report_button())
 namefield=lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None)
 filename=wait_for(namefield,timeout=30);name=prefix+".html" if filename.get("text","").endswith(".html") else prefix
 tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",name)
 wait_for(lambda root:namefield(root) if namefield(root) is not None and namefield(root).get("text","")==name else None,timeout=15)
 save=wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30)
 capture(prefix+"-picker");tap(save)
 reveal("Raport lokalny HTML zapisany i potwierdzony bajtowo.");capture(prefix+"-saved")
 paths=adb("shell","find /sdcard/Download /sdcard/Documents -name '"+prefix+"*.html' 2>/dev/null || true").decode().splitlines()
 assert len(paths)==1,paths
 raw=adb("exec-out","cat",paths[0]);assert check_doc(raw,partial)==row["anchor"]["goal_report068"]["html_sha"]
 (OUT/(prefix+".html")).write_bytes(raw)
 assert history()[-1]["anchor"]["plan_sha068"]==row["anchor"]["plan_sha068"]
 assert "goal_report068" not in history()[-1]["anchor"]
for i,(q,e) in enumerate(PRE):
 row=send(q,e,"goalreport068-"+str(i),False)
 if i==1:assert "goal_report068" not in row.get("anchor",{}),row
export(row,False)
for i,(q,e) in enumerate(PARTIAL):row=send(q,e,"goalreport068-partial-"+str(i),False)
export(row,True)
assert {name:adb("exec-out","cat","/sdcard/Documents/BobQA/"+name) for name in FILES}==FILES
print("PASS Android actual local HTML documents saved, full/partial exact digest, source bytes preserved.",flush=True)
