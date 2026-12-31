"""Actual chat pressure safeguard with synthetic OS samples and real processes.
Do not treat as physical RAM-pressure measurement."""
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
private("rm","-f","files/qa-cold-profile-before066.json")
private("touch","files/qa-coldstart066","files/qa-coldready066","files/qa-pressure-sustained066")
private("rm","-f","files/qa-pressure-transient066","files/qa-coldspawn066")
adb("logcat","-c")
try:
 expected_pid=start()
 before=profile_before()
 submit("Napisz opis: Pierwszy tekst testowy.",expected_pid)
 await_trace("pressure stopped engine=null")
 node("dwa kolejne pomiary");last_turn("dwa kolejne pomiary","Napisz opis: Pierwszy tekst testowy.")
 trace=traces()
 assert "pressure sample=1 low=true" in trace and "pressure sample=2 low=true" in trace and "completion" not in trace
 capture("pressure066-sustained")
 private("rm","-f","files/qa-pressure-sustained066")
 private("touch","files/qa-pressure-transient066")
 submit("Napisz opis: Drugi tekst testowy.",expected_pid)
 node("QA gotowa odpowiedź");last_turn("QA gotowa odpowiedź","Napisz opis: Drugi tekst testowy.")
 trace=traces()
 assert trace.count("spawn alive=true")==2 and trace.count("completion")==1 and "pressure sample=2 low=false" in trace
 assert profile_after()==before
 capture("pressure066-transient-recovery")
 print("PASS Android actual chat: two confirmed low-RAM samples stop cold child before inference; transient clears and next child completes; prior failure excluded; profile preserved (OS samples synthetic).")
except BaseException:
 evidence("failed-before-cleanup")
 raise
finally:
 adb("shell","am","force-stop",pkg)
 private("rm","-f","files/qa-coldstart066","files/qa-coldready066","files/qa-coldspawn066","files/qa-cold-model.gguf","files/qa-cold-profile-before066.json","files/qa-pressure-sustained066","files/qa-pressure-transient066")
