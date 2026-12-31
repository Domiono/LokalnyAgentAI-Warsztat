"""Actual chat failure/recovery and PBR heavy boundary on disposable emulator; synthetic model only."""
import os,time,json,xml.etree.ElementTree as ET
from pathlib import Path
from android_perf_evidence066 import start,submit,evidence,check_alive
from android_controls import adb,node,capture,last_turn
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*args):return adb("shell","run-as",pkg,*args)
def traces():return adb("logcat","-d","-s","BobColdQA:I","BobCleanupQA:I").decode()
def await_trace(text,timeout=25):
 until=time.monotonic()+timeout
 while time.monotonic()<until:
  check_alive(expected_pid,"cleanup-trace")
  if text in traces():return
  time.sleep(.2)
 raise AssertionError("Missing "+text+"\n"+traces())
def preferences():
 r=ET.fromstring(adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"))
 assert r.tag=="map"
 profile={}
 for k,t in (("selected_model","string"),("use7b","boolean")):
  q=r.findall("*[@name='"+k+"']");assert len(q)<=1
  if q:
   assert q[0].tag==t
   profile[k]=q[0].text if t=="string" else q[0].get("value")=="true"
 return profile,json.loads(r.find("string[@name='chat_history']").text)
markers=["qa-coldstart066","qa-coldready066","qa-coldspawn066","qa-cold-model.gguf","qa-cold-profile-before066.json","qa-enginecleanup-fail070","qa-enginecleanup-dead070"]
adb("shell","am","force-stop",pkg)
private("mkdir","-p","files")
private("rm","-f",*["files/"+m for m in markers])
private("touch","files/qa-coldstart066","files/qa-enginecleanup-fail070")
adb("logcat","-c")
try:
 expected_pid=start()
 before=json.loads(adb("exec-out","run-as",pkg,"cat","files/qa-cold-profile-before066.json"));assert set(before)<={"selected_model","use7b"}
 first="Napisz opis: Pierwszy tekst testowy."
 submit(first,expected_pid)
 await_trace("forced generic startup failure")
 await_trace("generic owner alive=false engine=null")
 node("QA start nieudany.");last_turn("QA start nieudany.",first)
 p,h=preferences();assert p==before and h[-1]["anchor"]["kind"]=="interrupted_generation"
 assert "completion" not in traces()
 capture("cleanup070-generic-failure")
 private("rm","-f","files/qa-enginecleanup-fail070")
 private("touch","files/qa-coldready066")
 second="Napisz opis: Drugi tekst testowy."
 submit(second,expected_pid)
 node("QA gotowa odpowiedź");last_turn("QA gotowa odpowiedź",second)
 assert traces().count("spawn alive=true")==2 and traces().count("completion")==1
 capture("cleanup070-recovered")
 # An already-dead owner is injected only after a real previously-live child
 # and before production heavy boundary. Real 1024px PBR route must succeed.
 private("touch","files/qa-enginecleanup-dead070")
 material="Zrob material PBR drewna 1024"
 submit(material,expected_pid)
 await_trace("actual dead owner retained=true")
 await_trace("exact dead owner normalized=true")
 node("1024×1024");last_turn("1024×1024",material)
 p,h=preferences();assert p==before
 capture("cleanup070-heavy")
 private("rm","-f","files/qa-enginecleanup-dead070")
 third="Napisz opis: Trzeci tekst testowy."
 submit(third,expected_pid)
 node("QA gotowa odpowiedź");last_turn("QA gotowa odpowiedź",third)
 assert traces().count("spawn alive=true")==3 and traces().count("completion")==2
 assert preferences()[0]==before
 capture("cleanup070-restored")
 print(traces())
 print("PASS actual Android UI generic cold-failure owner reaped; next prompt recovered; dead owner normalized before real 1024 PBR; selected profile and prior context preserved.")
except BaseException:
 evidence("cleanup070-failed-before-cleanup")
 raise
finally:
 adb("shell","am","force-stop",pkg)
 private("rm","-f",*["files/"+m for m in markers])
