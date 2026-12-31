"""Actual disposable Android chat, inspect only synthetic saved job state."""
import time,os,json,re,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
import shlex
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def reveal(text):
 for i in range(20):
  root=ET.fromstring(dump())
  found=next((n for n in reversed(list(root.iter("node"))) if text in n.get("text","")),None)
  if found is not None:return found
  scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  y1,y2=(b+30,d-30) if i<10 else (d-30,b+30)
  adb("shell","input","swipe",str(x),str(y1),str(x),str(y2),"450");time.sleep(1)
 capture("unrevealed");raise RuntimeError("Missing actual chat text")
def history():
 assert adb("get-serialno").startswith(b"emulator-")
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
from android_input065 import send_exact as send_text

def send(q,expected,label):
 send_text(q);reveal(expected);last_turn(expected,submitted=q);capture(label);return history()[-1]
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from research_trace_fixture068 import Q,ASK_ASCII,CHOOSE,SECOND_ASCII,CERTAIN,FRESH_ASCII,CHOICE_EXPECTED,RESOLVE_EXPECTED,SOURCE_EXPECTED,CERTAIN_EXPECTED,CONFLICT,NUMERIC,URLS
from research_measure_fixture067 import Q_ASCII as MATRIX_Q,BODY as MATRIX_BODY,EXPECTED as MATRIX_EXPECTED,URLS as MATRIX_URLS
r=send(Q,CONFLICT,"trace068-initial")
r=send(ASK_ASCII,CHOICE_EXPECTED,"trace068-choices")
assert "5 kg [S1]" in r["content"] and "7 kg [S2]" in r["content"] and len(r["anchor"]["evidence_trace068"]["proof"])==2,r
r=send(CHOOSE,RESOLVE_EXPECTED,"trace068-resolved")
assert NUMERIC[1] in r["content"] and NUMERIC[0] not in r["content"] and "evidence_trace068" not in r["anchor"],r
r=send(SECOND_ASCII,SOURCE_EXPECTED,"trace068-source")
assert NUMERIC[1] in r["content"],r
r=send(CERTAIN,CERTAIN_EXPECTED,"trace068-certain")
assert CONFLICT in r["content"] and "99 kg" not in r["content"],r
log=adb("logcat","-d","-s","BobTrace068QA:I").decode()
assert log.count("search ")==1 and log.count("read ")==2,log
send(FRESH_ASCII,"Ponowny odczyt tego samego publicznego źródła","trace068-refresh")
r=send(MATRIX_Q,"Pola z pasującym odczytem: 2/2","trace068-matrix")
send("Ktory jest lzejszy i o ile?",MATRIX_EXPECTED,"trace068-difference")
r=send(ASK_ASCII,"To różnica obliczona lokalnie","trace068-derived")
assert all(v in r["content"] for v in MATRIX_BODY),r
send("Ktory jest lzejszy i o ile?",MATRIX_EXPECTED,"trace068-difference-again")
r=send("Skad 7.5 kg?","To wartość wejściowa","trace068-input-proof")
assert MATRIX_BODY[0] in r["content"] and MATRIX_BODY[1] not in r["content"],r
log=adb("logcat","-d","-s","BobTrace068QA:I").decode()
assert log.count("search ")==3 and log.count("read ")==5 and log.count("read "+URLS[1])==2,log
for url in URLS[:1]+MATRIX_URLS:assert log.count("read "+url)==1,log
print("PASS Android actual chat: local evidence cursor, exact number proof, ordinal source, certainty, derived difference, explicit refresh.",flush=True)
