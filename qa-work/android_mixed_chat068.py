"""Actual old vs new long mixed chat Android UI, exact view retention and ART allocation."""
import os,re,time,json,hashlib,statistics,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,last_turn,capture
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob"
def private(*a):return adb("shell","run-as",pkg,*a)
def trace():return adb("logcat","-d","-s","BobMixedQA:I").decode()
def journal():
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def hashes(h):
 names=[r.get("image") for r in h if r.get("image")];assert len(names)==4
 result={}
 for name in names:
  body=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
  assert hashlib.sha256(body).hexdigest()+".png"==name;result[name]=len(body)
 assert sum(result.values())<=2*1024*1024
 return result
def events():
 return [(kind,int(kept),int(opened),int(ns),int(alloc)) for kind,kept,opened,ns,alloc in re.findall(r"(full|append) kept=(\d+) open=(\d+) ns=(\d+) alloc=(\d+)",trace())]
def await_count(n):
 until=time.monotonic()+35
 while time.monotonic()<until:
  rows=events()
  if len(rows)>=n:return rows
  time.sleep(.2)
 raise AssertionError(trace())
def run(old):
 adb("shell","am","force-stop",pkg);assert b"Success" in adb("shell","pm","clear",pkg)
 private("mkdir","-p","files");private("touch","files/qa-mixed068")
 if old:private("touch","files/qa-mixed-old068")
 adb("logcat","-c")
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
 first=journal();assert len(first)==24;orig=hashes(first)
 e=await_count(1);assert e[-1][0]=="full" and e[-1][2]==4,e
 count=len(e)
 for i in range(4):
  q="ile ram zuzywa bob";send_exact(q);node("Rzeczywisty odczyt RAM");last_turn("Rzeczywisty odczyt RAM",submitted=q)
  e=await_count(count+2*(i+1))
 rows=e[count:]
 assert len(rows)==8 and all(x[2]==4 and x[3]>0 and x[4]>=0 for x in rows),rows
 assert all(x[0]==("full" if old else "append") and x[1]==(0 if old else 23) for x in rows),rows
 final=journal();assert final[:24]==first and len(final)==32 and hashes(final)==orig
 capture("mixedchat068-"+("before" if old else "after"))
 print("Actual",("old" if old else "new"),rows,"hashes",orig,flush=True)
 return rows
try:
 old=run(True);new=run(False)
 old_ns=statistics.median(x[3] for x in old);new_ns=statistics.median(x[3] for x in new)
 old_alloc=statistics.median(x[4] for x in old);new_alloc=statistics.median(x[4] for x in new)
 print("Actual median UI render ns",old_ns,new_ns,"ART allocated bytes",old_alloc,new_alloc)
 # Benefit must be material in native device, not theoretical row counts.
 assert old_ns>1.3*new_ns and old_alloc>1.3*new_alloc,(old_ns,new_ns,old_alloc,new_alloc)
 # Actual same-size, same-mtime mutation after visible verified preview.
 prior=journal();orig=hashes(prior);count=len(events());private("touch","files/qa-mixed-tamper")
 q="ile ram zuzywa bob";send_exact(q);node("Rzeczywisty odczyt RAM");last_turn("Rzeczywisty odczyt RAM",submitted=q)
 e=await_count(count+2)[count:];assert len(e)==2 and all(x[0]=="full" and x[2]==3 for x in e),e
 m=re.search(r"tampered ([a-f0-9]{64}\.png)",trace());assert m and m[1] in orig
 after=journal();assert after[:len(prior)]==prior
 for name,size in orig.items():
  data=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
  assert len(data)==size and (hashlib.sha256(data).hexdigest()+".png"==name)==(name!=m[1])
 print("PASS Android actual mixed chat: exact retained View objects, four original attached previews and hashes, faster renders and reduced actual ART allocation; same timestamp/length mutated preview held and its view removed.")
except BaseException:
 Path("result/mixedchat068-crash.txt").write_bytes(adb("logcat","-d","-b","crash","-b","main"));raise
finally:
 adb("shell","am","force-stop",pkg);private("rm","-f","files/qa-mixed068","files/qa-mixed-old068","files/qa-mixed-seeded","files/qa-mixed-tamper")
