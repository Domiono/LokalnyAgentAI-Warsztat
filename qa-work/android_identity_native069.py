"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text, toward_bottom=True):
 # Preview panel follows the entire (potentially tall) chat answer in the
 # same ScrollView; swipe UP to reach it, not down to older messages.
 # Search in both directions so an expanded panel or short viewport can
 # still expose the navigation controls. Search content-desc as well.
 for index in range(20):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","") or text in n.get("content-desc","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  down = toward_bottom if index<10 else not toward_bottom
  y1,y2=(d-45,b+45) if down else (b+45,d-45)
  adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text "+repr(text))
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label):
 send_text(q);reveal(expected,toward_bottom=False);last_turn(expected,submitted=q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from identity_native069_fixture import *
for j,(q,provider,selected,expected,site) in enumerate(CASES):
 r=send(q,"Sprawdziłem publiczne strony",f"identitynative069-{j}-search");saved=r["anchor"];check_anchor(saved,selected)
 assert "Wspólne deklaracje pochodzenia: 1; zachowane rezerwowo: 1." in r["content"],r
 for u in selected:
  for quote in quotes(u):assert quote in r["content"],r
 assert "UNVERIFIED_SNIPPET" not in r["content"],r
 tap(reveal("Podgląd pracy"))
 for i in reversed(range(len(provider))):
  reveal(f"Odczyt {i+1} z {len(provider)}")
  # The preview body is a single real TextView containing the address and
  # candidate caption; a chat answer or link cannot match the condition.
  phrase=DEFERRED if i==1 else f"źródło [S{1 if i==0 else 2}]"
  for attempt in range(20):
   root=ET.fromstring(dump())
   found=next((n for n in root.iter("node") if n.get("class")=="android.widget.TextView" and provider[i] in n.get("text","") and phrase in n.get("text","")),None)
   if found is not None:break
   scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
   a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2;y1,y2=(d-45,b+45) if attempt<10 else (b+45,d-45)
   adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(.6)
  else:capture("identitynative069-preview-missing");raise AssertionError((provider[i],phrase))
  if i==1:assert "[S" not in found.get("text",""),found.attrib
  capture(f"identitynative069-{j}-preview-{i}")
  if i:tap(reveal("Poprzednia",toward_bottom=False))
 r=send(FOLLOW,expected,f"identitynative069-{j}-audit");check_anchor(r["anchor"],selected);assert site in r["content"],r
 for n,u in enumerate(selected,1):assert f"[S{n}] {u}" in r["content"],r
 assert r["anchor"]["read_sources"]==saved["read_sources"],r
log=adb("logcat","-d","-s","BobIdentityNative069:I").decode()
assert [line.split("search ",1)[1] for line in log.splitlines() if "search " in line]==QUERIES,log
assert [line.split("read ",1)[1] for line in log.splitlines() if "read " in line]==READS and CANON not in log,log
print("PASS Android actual chat: exact preview arrival, reserved S3, preserved two-source S1/S2, no canonical fetch",flush=True)
