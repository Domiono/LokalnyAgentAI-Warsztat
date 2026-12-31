"""Actual disposable Android ordinary draft → independent review → protected revision/approval hold."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from review_revision_fixture069 import FILES,PREP,Q,REVIEW,DEPENDENTS,EXPECTED_DRAFT,BAD_REVISION,REGRESSION
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for name,body in FILES.items():
 f=OUT/name;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(body);adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(name).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text,latest=False):
 for _ in range(10):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-30 if latest else b+30),str(x),str(b+30 if latest else d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 # SharedPreferences can be read while its XML is being rewritten. Retry
 # only transient parse failures; never treat an empty/corrupt read as history.
 for attempt in range(8):
  raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
  try:
   root=ET.fromstring(raw)
   assert root.tag=="map",root.tag
   entry=root.find("string[@name='chat_history']")
   rows=json.loads(entry.text or "") if entry is not None else []
  except (ET.ParseError,json.JSONDecodeError):
   if attempt==7:raise
   print("Transient synthetic SharedPreferences parse failure; rereading",flush=True)
   time.sleep(.25);continue
  assert isinstance(rows,list) and all(isinstance(row,dict) for row in rows)
  return rows
 raise AssertionError("Unreachable history retry")
from android_input065 import send_exact as send_text

def send(q,expected,label,preview=False):
 import unicodedata
 typed="".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
 assert typed.isascii()
 # Wait for the fresh persisted exact pair before relying on visible text.
 before=len(history());send_text(typed)  # send_exact verifies the actual input before submit
 latest=None
 until=time.monotonic()+120
 while time.monotonic()<until:
  rows=history()
  if len(rows)>=before+2 and rows[-2].get("role")=="user" and rows[-1].get("role")=="assistant":
   latest=rows[-2:]
   assert latest[0].get("content")==typed,latest
   assert expected in latest[1].get("content",""),latest
   break
  time.sleep(1)
 else:
  capture(label+"-no-fresh-pair")
  (OUT/(label+"-history.json")).write_text(json.dumps(history(),ensure_ascii=False),encoding="utf-8")
  raise AssertionError("No fresh exact submitted pair after 120 seconds")
 (OUT/(label+"-latest-pair.json")).write_text(json.dumps(latest,ensure_ascii=False),encoding="utf-8")
 # Fresh response must also be visible in actual UI, not only in saved state.
 reveal(expected,latest=True);last_turn(expected,submitted=typed);capture(label);return latest[1]
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
node("Projekt: BobQA")
send(PREP,"Przygotowałem ograniczoną poprawkę","reviewrevision069-ordinary",False)
# The original stage has no independent caller tests. Add only synthetic
# evidence after staging so the next real review is the sole specialized marker.
def visible_draft(label):
 tap(reveal("Pokaż szczegóły poprawki",latest=True))
 detail=wait_for(lambda root:next((n for n in root.iter("node") if n.get("resource-id")=="android:id/message" and "PO:" in n.get("text","")),None)).get("text","")
 assert "Price.py" in detail and EXPECTED_DRAFT.decode().rstrip() in detail and "200.0" not in detail,detail
 capture(label)
 done=wait_for(lambda root:next((n for n in root.iter("node") if n.get("resource-id")=="android:id/button1" and n.get("text","").casefold()=="wróć do rozmowy"),None));tap(done)
 return detail
ordinary=visible_draft("reviewrevision069-original-detail")
for n,b in DEPENDENTS.items():
 f=OUT/n;f.write_bytes(b);adb("push",str(f),"/sdcard/Documents/BobQA/"+n)
row=send(REVIEW,"utracone 3","reviewrevision069-reviewed",False)
assert "oczekiwano -1898, obecnie -1898, po zmianie 82" in row["content"] and "invoice.py:1 korzysta z Price.py" in row["content"]
for n,b in {**FILES,**DEPENDENTS}.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+n)==b
send(Q,BAD_REVISION,"reviewrevision069-edit-held",False)
assert visible_draft("reviewrevision069-held-detail")==ordinary
# Real approval after attempted revision must still apply the original review
# guard, not a freshly constructed generic Proposal without its proof.
before=len(history());tap(reveal("Zapisz poprawkę"))
modal=wait_for(lambda root:next((v for v in root.iter("node") if v.get("resource-id")=="android:id/button1" and v.get("text","").lower()=="zapisz"),None));tap(modal)
for _ in range(90):
 rows=history()
 if len(rows)>before and rows[-1].get("role")=="assistant":
  assert REGRESSION in rows[-1]["content"],rows[-1]
  break
 time.sleep(1)
else:raise AssertionError("Approval did not append fresh rejection")
reveal(REGRESSION,latest=True);capture("reviewrevision069-approval-held")
for n,b in {**FILES,**DEPENDENTS}.items():assert adb("exec-out","cat","/sdcard/Documents/BobQA/"+n)==b
print("PASS Android actual ordinary proposal reviewed with independent caller tests; generic revision blocked, original review still blocks approval, all source/test bytes unchanged",flush=True)
