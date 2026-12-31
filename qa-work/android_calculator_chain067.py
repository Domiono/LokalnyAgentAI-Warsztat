"""Actual Android text version switching; no filesystem or model operations."""
import os,time,sys,json,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from calculator_chain_fixture067 import STEPS
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def history():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
for i,(q,expected) in enumerate(STEPS):
 send_exact(q);last_turn(expected,submitted=q);capture("calculatorchain067-"+str(i))
 row=history()[-1];a=row.get("anchor",{})
 if i==1:assert a["exact_n067"]=="1" and a["exact_d067"]=="1"
 if i in (6,7,8):assert a["exact_n067"]=="105" and a["unit"]=="zl"
 if i==9:assert a["exact_n067"]=="100" and a["unit"]=="zl"
print("PASS Android actual arithmetic chain, exact rational, currency, invalid recovery and plan",flush=True)
