"""Actual long chat, synthetic local text model process, original attachment bytes retained."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,last_turn,capture
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*a):return adb("shell","run-as",pkg,*a)
def journal():
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def artifact_hashes(h):
 rows=[x for x in h if x.get("image")];assert len(rows)==1
 result={}
 for key in ("image","archive"):
  name=rows[0][key];raw=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
  assert hashlib.sha256(raw).hexdigest()==name.split(".")[0]
  result[key]=hashlib.sha256(raw).hexdigest()
 return result
adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-light-coder067","files/qa-context068")
adb("logcat","-c")
try:
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
 before=journal();assert len(before)==39;original=artifact_hashes(before)
 send_exact("Napisz opis: nastepne podsumowanie testowe.");node("QA gotowa odpowiedź rozmowy.");last_turn("QA gotowa odpowiedź rozmowy.",submitted="Napisz opis: nastepne podsumowanie testowe.")
 log=adb("logcat","-d","-s","BobContextQA:I").decode();m=re.search(r"full=(\d+) projected=(\d+) same=true",log);assert m and int(m[1])>10*int(m[2]),log
 after=journal();assert len(after)==40 and after[:-2]==before[1:] and artifact_hashes(after)==original
 capture("contextprojection068-after")
 assert "spawn bielik-15b-chat.gguf" in adb("logcat","-d","-s","BobLightQA:I").decode()
 print("PASS actual Android chat: exact old/projected model payload; original research/PNG/archive retained after actual synthetic child response;",log)
except BaseException:
 Path("result/contextprojection068-crash.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-light-coder067","files/qa-context068","files/qa-context068-seeded")
