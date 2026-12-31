"""Actual Android SAF search previous/current, provider queries, scoped rename."""
import os,sys,time,json,re,tempfile,statistics,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from project_search_fixture069 import fixture
from android_controls import adb,node,tap,dump,wait_for,capture,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";dest="/sdcard/Documents/BobQA"
def private(*a):return adb("shell","run-as",pkg,*a)
def trace():return adb("logcat","-d","-s","BobProjectSearchQA:I").decode()
def entries():return re.findall(r"mode=(old|new) locations=(true|false) queries=(\d+) ns=(\d+) alloc=(\d+) sha=([0-9a-f]{64})",trace())
def await_trace(count):
 until=time.monotonic()+60
 while time.monotonic()<until:
  rows=entries()
  if len(rows)>=count:return rows[-1]
  time.sleep(.2)
 raise AssertionError(trace())
files=fixture();adb("shell","mkdir","-p",dest)
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 for name,raw in files.items():
  p=d/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
 adb("push",str(d/"src"),dest+"/");assert adb("exec-out","cat",dest+"/src/hit.txt")==files["src/hit.txt"]
private("mkdir","-p","files");private("touch","files/qa-search069");adb("logcat","-c")
adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Bob AI")
try:
 for _ in range(4):
  if any("documentsui" in n.get("package","") for n in ET.fromstring(dump()).iter("node")):break
  tap(node("Projekt:"));time.sleep(2)
 def location(root):
  rows=[n for n in root.iter("node") if "documentsui" in n.get("package","")]
  for n in rows:
   if n.get("resource-id","").endswith(":id/breadcrumb_text") and n.get("text")=="BobQA":return ("ready",n)
  for label in ("BobQA","Documents"):
   for n in rows:
    if n.get("resource-id")=="android:id/title" and n.get("text")==label and n.get("enabled")=="true":return (label,n)
 for _ in range(3):
  where,n=wait_for(location)
  if where=="ready":break
  tap(n);time.sleep(2)
 else:raise AssertionError("Synthetic BobQA folder missing")
 tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("resource-id")=="android:id/button1" and n.get("text","").casefold()=="use this folder" and n.get("enabled")=="true"),None)))
 tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").casefold()=="allow" and n.get("enabled")=="true"),None)))
 node("Projekt: BobQA")
 def turn(q,expected,mode):
  if mode=="old":private("touch","files/qa-search-old069")
  else:private("rm","-f","files/qa-search-old069")
  count=len(entries());send_exact(q);row=await_trace(count+1);assert row[0]==mode;node(expected);_,answer=last_turn(expected,submitted=q)
  return answer,row
 q="Znajdz w projekcie never_present";expected="Nie znalazłem pasujących fragmentów"
 values={"old":[],"new":[]}
 for i in range(2):
  for mode in ("old","new"):
   answer,row=turn(q,expected,mode);values[mode].append(row)
   if mode=="old":prior=answer;prior_sha=row[-1]
   else:assert answer==prior and row[-1]==prior_sha
 capture("projectsearch069-negative")
 for q,expected in (("Znajdz w projekcie bob_needle","Znalezione fragmenty"),("Znajdz komunikat bledu bob_needle w projekcie","Znalezione miejsca komunikatu")):
  before,a=turn(q,expected,"old");after,b=turn(q,expected,"new");assert before==after and a[-1]==b[-1]
  assert "token=BOB_NEEDLE" not in after
  capture("projectsearch069-"+("location" if q.startswith("Znajdz komunikat") else "positive"))
 # Change only a synthetic sibling path just before final real provider walk.
 private("touch","files/qa-search-mutate069")
 send_exact("Znajdz w projekcie never_present")
 until=time.monotonic()+60
 while time.monotonic()<until and "await actual fixture rename" not in trace():time.sleep(.2)
 assert "await actual fixture rename" in trace(),trace()
 adb("shell","mv",dest+"/src/f00.txt",dest+"/src/renamed.txt")
 try:
  private("rm","-f","files/qa-search-mutate069")
  node("Lista plików zmieniła się podczas wyszukiwania")
  last_turn("Lista plików zmieniła się podczas wyszukiwania",submitted="Znajdz w projekcie never_present")
  capture("projectsearch069-stale")
 finally:adb("shell","mv",dest+"/src/renamed.txt",dest+"/src/f00.txt")
 for name,data in files.items():assert adb("exec-out","cat",dest+"/"+name)==data
 for metric,index in (("provider_queries",2),("elapsed_ns",3),("art_alloc",4)):
  old=statistics.median(int(r[index]) for r in values["old"]);new=statistics.median(int(r[index]) for r in values["new"]);print(metric,old,new)
  if metric=="provider_queries":assert old>new*3
  elif metric=="elapsed_ns":assert old>new*1.3
  else:assert old>new*1.5
 print(trace());print("PASS actual Android project source search exact results/locations, provider work reduction, mutated path held, all original bytes unchanged")
finally:
 private("rm","-f","files/qa-search069","files/qa-search-old069","files/qa-search-mutate069");adb("shell","am","force-stop",pkg)
