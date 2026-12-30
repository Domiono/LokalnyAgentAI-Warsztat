"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,send_text,last_turn,OUT
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for _ in range(10):
  root=ET.fromstring(dump())
  found=next((n for n in root.iter("node") if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def send(q,expected,label,preview=True):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label)
 row=history()[-1]
 if preview:
  assert row.get("anchor",{}).get("kind")=="local_blender",row
  image=row.get("image","");assert re.fullmatch(r"[a-zA-Z0-9._-]+",image),row
  png=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+image)
  assert png.startswith(b"\x89PNG\r\n\x1a\n") and len(png)>1000
  (OUT/(label+"-preview.png")).write_bytes(png)
  return row["anchor"]["recipe"]
 return row
a=send("Zbuduj szkic 3D z bryly box podstawa 18x18x2 cm","Części: podstawa.","base")
b=send("Dodaj do szkicu 3D walec slupek 3x3x25 cm na czesci podstawa","Części: podstawa, slupek.","stem")
c=send("Dodaj do szkicu 3D prostopadloscian uchwyt 12x5x3 cm na czesci slupek","Części: podstawa, slupek, uchwyt.","complete")
assert a["parts"]==c["parts"][:1] and b["parts"]==c["parts"][:2]
assert abs(c["parts"][-1]["position"][2]+c["parts"][-1]["size"][2]/2-.3)<1e-8
(OUT/"recipe.json").write_text(json.dumps(c,indent=2))
send("Dodaj do szkicu 3D walec drugi 3x3x25 cm na czesci podstawa","Nie zmieniłem szkicu","overlap",False)
assert send("Cofnij zmiane szkicu 3D","Cofnąłem zmianę","undo")==b
assert send("Ponow zmiane szkicu 3D","Ponowiłem zmianę","redo")==c
print("PASS Android actual chat: named sketch components, data preservation, overlap refused, undo/redo",flush=True)
