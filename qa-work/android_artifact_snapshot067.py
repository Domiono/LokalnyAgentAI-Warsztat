"""Actual Android chat and exact observed photo ID over real loopback transport."""
import os,time,sys,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,capture
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from artifact_snapshot_fixture067 import LocalArtifacts,PREFIX
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";port=39868;fixture=LocalArtifacts(port)
def private(*a):return adb("shell","run-as",pkg,*a)
def prefs():return ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
try:
 adb("reverse","tcp:"+str(port),"tcp:"+str(port))
 adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-artifact-snapshot067")
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("QA warsztat gotowy")
 tap(node("Sprawdź wynik teraz"));node("Gotowe. Oto Twój obraz.")
 state=prefs();assert state.find("string[@name='chat_run']") is None
 rows=json.loads(state.find("string[@name='chat_history']").text)
 hits=[row for row in rows if "Gotowe. Oto Twój obraz." in row.get("content","")]
 assert len(hits)==1;name=hits[0]["image"]
 assert name==hashlib.sha256(fixture.a).hexdigest()+".png"
 raw=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert raw==fixture.a and raw!=fixture.b
 assert fixture.list_reads==1,fixture.calls
 assert fixture.calls.count(("GET",PREFIX+"/actions/artifacts/52/zip"))==1
 assert not any(path.endswith("/53/zip") for _,path in fixture.calls)
 assert all(m=="GET" for m,_ in fixture.calls)
 capture("artifact-snapshot067-result")
 print("PASS Android actual chat: one metadata GET, original ID52 exact saved PNG, one completion; alternate ID53 never requested; zero POST")
except BaseException:
 Path("result/artifact-snapshot067-crash.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-artifact-snapshot067")
 adb("reverse","--remove","tcp:"+str(port));fixture.close()
