"""Actual Android text version switching; no filesystem or model operations."""
import os,time,sys,json,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from text_versions_fixture067 import STEPS
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def history():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
for i,(q,expected) in enumerate(STEPS):
 send_exact(q);last_turn(expected,submitted=q,exact=i in (0,1,2,4,6,8,9,10,11));capture("textversions067-"+str(i))
 row=history()[-1];a=row.get("anchor",{})
 if i==2:first_id=a["draft_version065"]
 if i in (4,8):assert a["draft_version065"]==first_id
 if i==12:assert len(a["text_versions067"])==1 and "Ala ma psa." not in row["content"]
print("PASS Android actual text versions, resume exact lineage, backward and forward, undo, isolation",flush=True)
