"""Actual disposable Android conversation: two unrelated natural-language scenes."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from parametric_revision_fixture069 import *
from natural_chat import fold
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def history():
 data=adb("exec-out","run-as","pl.localagent.ai.bob","sh","-c","if [ -f shared_prefs/private_agent.xml ]; then cat shared_prefs/private_agent.xml; else echo '<map/>'; fi")
 item=ET.fromstring(data).find("string[@name='chat_history']")
 return json.loads(item.text) if item is not None and item.text else []
def fresh_pair(before,after,q,expected):
 # ChatProtocol.append retains 39 preceding rows. Two new rows therefore
 # retain at most 38 older entries. Require the exact new suffix, not an
 # older matching generic answer or a pre-existing identical request.
 if len(after)<2 or after[:-2]!=before[-38:]:return None
 user,row=after[-2:]
 if user.get("role")!="user" or user.get("content")!=q:return None
 if row.get("role")!="assistant" or expected not in row.get("content",""):return None
 return row
def read_current(before,q,expected):
 deadline=time.monotonic()+120
 while time.monotonic()<deadline:
  try:
   rows=history()
   row=fresh_pair(before,rows,q,expected)
   if row is not None:return rows,row
  except (ET.ParseError,ValueError):pass
  time.sleep(1)
 capture("unconfirmed-latest")
 raise RuntimeError("New exact persisted request/answer pair missing")
def scroll_root(xml):
 root=ET.fromstring(xml)
 scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
 a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")))
 assert d-b>100 and c>a
 return root,((a+c)//2,b+30,d-30)
def swipe(bounds,newer):
 x,top,bottom=bounds;a,b=(bottom,top) if newer else (top,bottom)
 adb("shell","input","swipe",str(x),str(a),str(x),str(b),"450");time.sleep(.65)
def exact_answer(root,answer):
 return any(x.get("text","")==answer for x in root.iter("node"))
def signature(root):
 return tuple((x.get("text"),x.get("bounds"),x.get("class")) for x in root.iter("node"))
def newest_end():
 previous=None;stable=0
 for _ in range(28):
  xml=dump();root,bounds=scroll_root(xml);sig=signature(root)
  stable=stable+1 if sig==previous else 0
  if stable>=2:return xml,root,bounds
  previous=sig;swipe(bounds,True)
 raise RuntimeError("Could not establish newest chat end")
def reveal(answer,rows,label):
 # Begin at newest end; only then scroll toward older messages if the
 # current response text sits above its thumbnail. Use full receipt text.
 xml,root,bounds=newest_end()
 for _ in range(20):
  if exact_answer(root,answer):
   assert history()==rows,"history changed during visible result check"
   (OUT/(label+".xml")).write_text(xml);(OUT/(label+".png")).write_bytes(adb("exec-out","screencap","-p"))
   assert history()==rows,"history changed during result capture"
   return
  previous=signature(root);swipe(bounds,False)
  xml=dump();root,bounds=scroll_root(xml)
  if signature(root)==previous:break
 capture("unrevealed");raise RuntimeError("Exact newest persisted answer not visible")
def send(q,expected,label):
 before=history()
 send_exact(q)
 rows,row=read_current(before,q,expected)
 reveal(row["content"],rows,label)
 last_turn(row["content"],submitted=q,exact=True)
 assert history()==rows
 return row
ANS={"box":"Utworzyłem otwarty pojemnik","arch":"Utworzyłem łuk półkolisty","helix":"Utworzyłem spiralną pochylnię","elbow":"Utworzyłem zakrzywiony kanał","loft":"Utworzyłem pustą bryłę","panel":"Utworzyłem płytę perforowaną"}
def save(row,label):
 assert row["anchor"]["kind"]=="local_chat_history" and row.get("image")
 archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive);data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
 (OUT/f"parametricrevision069-{label}.zip").write_bytes(data)
 rows=history();assert rows and rows[-1]==row
 # Locate the newest bottom end before accepting the save button.
 xml,root,bounds=newest_end()
 hits=[x for x in root.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"]
 assert hits and history()==rows,"Missing newest chat ZIP save"
 stem=f"parametricrevision069-{label}-export"
 (OUT/(stem+".xml")).write_text(xml)
 (OUT/(stem+".png")).write_bytes(adb("exec-out","screencap","-p"))
 assert history()==rows
 return data
def create(q,kind,label):
 row=send(fold(q),ANS[kind],label);return save(row,label),row["archive"]
def held(q,label):
 row=send(fold(q),"Nie zmieniłem wymiaru",label);assert not row.get("archive") and not row.get("image")
for case in CASES:
 label,source,q,kind,*_=case
 if source:old,oldname=create(source,kind,label+"-before")
 row=send(fold(q),"Zmieniłem tylko wskazany parametr modelu",label);new=save(row,label);proof=verify(old,new,case);anchor=row["anchor"]["parametric_revision069"]
 for k in proof:assert anchor[k]==proof[k],(k,anchor[k],proof[k])
 assert anchor["model_invoked"] is False
 assert adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+oldname)==old
 old=new;oldname=row["archive"]
create(panel.Q1,"panel","margin-before");held("Zmień średnicę otworów na 19 cm","margin")
create(arch.Q1,"arch","incompatible-before");held(BAD_INCOMPATIBLE,"incompatible")
create(box.Q1,"box","invalid-before");held(BAD_RADIUS,"invalid")
create(box.Q1,"box","stale-before");send(fold("Oblicz 2+3"),"5","unrelated");held(BAD_STALE,"stale")
print("PASS Android nine actual parameter edits, six geometry families and hold guards",flush=True)
