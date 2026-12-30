import time,re,xml.etree.ElementTree as ET
from multifacet060_fixture import *
from android_controls import adb,capture,dump,wait_for,node,tap,send_text,last_turn
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity")
def visible(text):
 for _ in range(10):
  root=ET.fromstring(dump())
  found=next((n for n in root.iter("node") if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next((n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView"),None)
  if scroll is None:time.sleep(2);continue
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+(d-b)//4),str(x),str(b+3*(d-b)//4),"650")
  time.sleep(1)
 capture("missing");raise AssertionError(text)
send_text(REQUEST)
a=visible(ROWS[2]).get("text","")
_,answer=last_turn(ROWS[2],submitted=REQUEST)
for x in ROWS[:3]:assert x in answer,answer
assert ROWS[3] not in answer and "500 zł" not in answer and "40 zł" not in answer and FINAL in answer,answer
capture("android-multifacet060")
# Inspect the actual research trace: canonical URL, not search preview.
from android_online059 import snapshot,find,swipe
for _ in range(8):
 root=snapshot();toggle=find(root,"Button","Podgląd pracy")
 if toggle is not None:break
 swipe(root,False)
else:raise AssertionError("Research preview missing")
tap(toggle)
for _ in range(8):
 root=snapshot()
 if any(FINAL in n.get("text","") and "źródło [S1]" in n.get("text","") and ROWS[0] in n.get("text","") for n in root.iter("node")):break
 swipe(root,False)
else:raise AssertionError("Canonical read trace missing")
capture("android-source060")
send_text("Sprawdz cytat S1: tarczy do betonu:")
visible("Znalazłem ten cytat")
send_text(OFFLINE)
visible("Nie potwierdzam odpowiedzi")
_,answer=last_turn("Nie potwierdzam odpowiedzi",submitted=OFFLINE)
assert "500 zł" not in answer and FINAL not in answer
capture("android-offline060")
send_text("czy mozesz przeszukiwac internet ?")
visible("Mogę odczytywać publiczne strony")
_,help_answer=last_turn("Mogę odczytywać publiczne strony",submitted="czy mozesz przeszukiwac internet ?")
assert "Nie sprawdziłem teraz połączenia" in help_answer
print("PASS Android capability: real route, no unsupported denial",flush=True)
send_text("mozesz wygenerowac model 3d samochodu?")
visible("dalszego dopracowania")
send_text('co to znaczy "dalszego dopracowania" ?')
visible("dodatkowego modelowania")
last_turn("dodatkowego modelowania",submitted='co to znaczy "dalszego dopracowania" ?')
print("PASS Android immediate context clarification",flush=True)
capture("android-context060")
send_text("mozesz wygenerowac model 3d krzesla?")
visible("Krzesło 3D z oparciem")
_,answer=last_turn("Krzesło 3D z oparciem",submitted="mozesz wygenerowac model 3d krzesla?")
raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
import json
history=json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
last=history[-1]
assert last["anchor"]["recipe"]["name"]=="chair",last
assert any(p["name"]=="backrest" for p in last["anchor"]["recipe"]["parts"]),last
assert last.get("image"),last
capture("android-chair060")
print("PASS Android chair actual saved recipe with visible image",flush=True)
send_text(COMPOST_REQ)
visible(COMPOST_TEXT)
_,answer=last_turn(COMPOST_TEXT,submitted=COMPOST_REQ)
assert COMPOST_URL in answer and "archived 99" not in answer,answer
send_text("Przeszukaj internet o moim koncie")
visible("Podaj publiczny temat bez prywatnych danych")
capture("android-explicit-research060")
print("PASS Android natural explicit public research reads source, private topic held",flush=True)
print("PASS Android actual UI: three current source clauses, canonical link, exact literal quote, offline refusal",flush=True)
