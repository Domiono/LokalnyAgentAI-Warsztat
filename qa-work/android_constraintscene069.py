"""Actual disposable Android conversation: two unrelated natural-language scenes."""
import time,os,json,re,xml.etree.ElementTree as ET,sys
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from constraint_scene_fixture069 import CASES,verify
from natural_chat import fold
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for _ in range(12):
  root=ET.fromstring(dump());found=next((x for x in root.iter("node") if text in x.get("text","")),None)
  if found is not None:return found
  scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing chat result")
def history():
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(data).find("string[@name='chat_history']").text)
def send(q,expected,label):
 send_exact(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return history()[-1]
for name,q,want in CASES:
 text=fold(q)
 row=send(text,"Utworzyłem lokalny model 3D z więzów" if want else "Nie utworzyłem modelu z więzów wymiarowych",f"constraintscene069-{name}")
 if want:
  assert row["anchor"]["kind"] in ("local_blender","local_chat_history") and row["anchor"]["constraint_scene069"]["model_invoked"] is False
  assert row["anchor"]["constraint_scene069"]["verified_steps"]==["derive","build","verify"]
  assert row.get("image")
  archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive)
  data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
  proof=verify(data,name);assert row["anchor"]["constraint_scene069"]["artifact_sha256"]==proof["artifact_sha"]
  (OUT/f"constraintscene069-{name}.zip").write_bytes(data)
  for _ in range(12):
   root=ET.fromstring(dump());hits=[x for x in root.iter("node") if x.get("text")=="Zapisz model 3D (ZIP)"]
   if hits:break
   scroll=next(x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView")
   a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2;adb("shell","input","swipe",str(x),str(d-40),str(x),str(b+40),"450");time.sleep(1)
  else:raise AssertionError("Missing chat ZIP save")
  capture(f"constraintscene069-{name}-export")
 else:assert not row.get("archive") and not row.get("image")
print("PASS Android 4 locally derived geometry constraint models and 5 held, actual GLB/dimensions/materials, no model/GitHub",flush=True)
# True UI precedence guards against the previously observed material fallback.
# The same APK must still route old exact layout, prose, source-goal and material-only.
from composition_model_fixture066 import Q as EXACT,verify as verify_exact
from natural_composition_fixture066 import Q2 as PROSE,verify as verify_prose
from scene_goal_fixture068 import CASES as LEGACY,verify as verify_legacy
from model_material_fixture067 import Q as WOOD,verify as verify_material
def legacy_archive(q,expected,label):
 row=send(fold(q),expected,label)
 assert row.get("image") and row["anchor"]["kind"] in ("local_blender","local_chat_history")
 assert "constraint_scene069" not in row["anchor"]
 archive=row["archive"];assert re.fullmatch(r"[a-f0-9]{64}\.zip",archive)
 data=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+archive)
 (OUT/f"{label}.zip").write_bytes(data);return data
verify_exact(legacy_archive(EXACT,"Utworzyłem własny model z układu","constraintscene069-legacy-exact"),EXACT)
verify_prose(legacy_archive(PROSE,"Zbudowałem model z opisu","constraintscene069-legacy-prose"),2)
name,q,want=LEGACY[0];assert want
verify_legacy(legacy_archive(q,"Utworzyłem zweryfikowany lokalny model 3D z celu","constraintscene069-legacy-goal"),name)
verify_material(legacy_archive(WOOD,"drewno we wszystkich 8 częściach","constraintscene069-legacy-material"),"chair_default")
print("PASS Android existing exact assembly, prose, source goal and material-only routes preserved",flush=True)

