"""Actual Android chat transient/stale synthetic health and real child process."""
import os,time,xml.etree.ElementTree as ET
from android_perf_evidence066 import start,submit,evidence,check_alive
from android_controls import adb,node,capture,send_text,last_turn
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):return adb("shell","run-as",pkg,*args)
def traces():return adb("logcat","-d","-s","BobColdQA:I").decode()
def await_trace(text,timeout=20):
 until=time.monotonic()+timeout
 while time.monotonic()<until:
  check_alive(expected_pid,"trace-wait")
  if text in traces():return
  time.sleep(.2)
 raise AssertionError(traces())
def profile_before():
 # This file was created by the actual launched Activity, reading just the
 # two real SharedPreferences keys without writing either. No shell quoting.
 import json
 raw=adb("exec-out","run-as",pkg,"cat","files/qa-cold-profile-before066.json")
 try:r=json.loads(raw)
 except ValueError as exc:raise AssertionError(f"Missing/malformed synthetic initial snapshot: {raw[:120]!r}") from exc
 assert isinstance(r,dict) and set(r)<= { "selected_model", "use7b" }
 if "selected_model" in r:assert type(r["selected_model"]) is str
 if "use7b" in r:assert type(r["use7b"]) is bool
 return (("present",r["selected_model"]) if "selected_model" in r else None,("present","true" if r["use7b"] else "false") if "use7b" in r else None)
def profile_after():
 # After actual chat history is persisted, independently read actual XML
 # through the same direct cat used by last_turn. Absence now is a failure.
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 r=ET.fromstring(raw);assert r.tag=="map"
 selected=r.findall("./*[@name='selected_model']")
 legacy=r.findall("./*[@name='use7b']")
 assert len(selected)<=1 and len(legacy)<=1
 if selected:assert selected[0].tag=="string"
 if legacy:assert legacy[0].tag=="boolean" and legacy[0].get("value") in ("true","false")
 return (("present",selected[0].text or "") if selected else None,("present",legacy[0].get("value")) if legacy else None)
adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("rm","-f","files/qa-cold-profile-before066.json","files/qa-warm-transient067","files/qa-warm-stale067","files/qa-coldspawn066")
private("touch","files/qa-coldstart066","files/qa-coldready066")
adb("logcat","-c")
try:
 expected_pid=start()
 before=profile_before()
 def turn(q):
  submit(q,expected_pid);node("QA gotowa odpowiedź");last_turn("QA gotowa odpowiedź",q)
 turn("Napisz opis: pierwsza scena.")
 private("touch","files/qa-warm-transient067")
 turn("Napisz opis: druga scena.")
 trace=traces();assert trace.count("warm transient missed")==1 and trace.count("spawn alive=true")==1 and trace.count("optional-cache-mib=0")==1 and trace.count("completion")==2,trace
 capture("modelcache069-transient")
 private("rm","-f","files/qa-warm-transient067")
 private("touch","files/qa-warm-stale067")
 turn("Napisz opis: trzecia scena.")
 trace=traces();assert trace.count("warm stale missed")==2 and trace.count("spawn alive=true")==2 and trace.count("optional-cache-mib=0")==2 and trace.count("completion")==3,trace
 assert profile_after()==before
 capture("modelcache069-recovered")
 print("PASS Android actual production command cache bound on both starts: transient kept existing child, second consecutive stale checks restarted same profile before next inference; exact three replies and profile preserved (synthetic health, real child)")
except BaseException:
 evidence("failed-before-cleanup")
 raise
finally:
 adb("shell","am","force-stop",pkg)
 private("rm","-f","files/qa-coldstart066","files/qa-coldready066","files/qa-coldspawn066","files/qa-cold-model.gguf","files/qa-cold-profile-before066.json","files/qa-warm-transient067","files/qa-warm-stale067")
