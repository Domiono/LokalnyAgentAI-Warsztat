"""Actual Android chat and localhost synthetic GitHub REST exact lookup."""
import os,time,sys,json,re,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,capture,last_turn,tap,dump
from android_input065 import send_exact
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from workshop_fixture066 import LocalWorkshop
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";port=39862
fixture=LocalWorkshop(port);fixture.mode="disabled"
def private(*args):return adb("shell","run-as",pkg,*args)
LABEL="Sprawdź / przywróć warsztat GitHub (online)"
def hits():return adb("logcat","-d","-s","BobWorkshop066QA:I").count(b"QA_WORKSHOP_EXPLICIT_ENTER")
def locate_scroll(text):
 def find(r):return next((n for n in r.iter('node') if n.get('text','').casefold()==text.casefold() and n.get('enabled')=='true' and bounds(n)),None)
 def bounds(n):
  b=list(map(int,re.findall(r'\d+',n.get('bounds',''))));return b if len(b)==4 and b[2]>b[0] and b[3]>b[1] else None
 for direction in (1,-1):
  for _ in range(20):
   r=ET.fromstring(dump());n=find(r)
   if n is not None:return n
   boxes=[bounds(n) for n in r.iter('node') if n.get('class')=='android.widget.ScrollView' and bounds(n)]
   if not boxes:break
   x,y,x2,y2=max(boxes,key=lambda b:b[3]-b[1]);m=(x+x2)//2;lo=int(y+(y2-y)*.25);hi=int(y+(y2-y)*.75)
   adb('shell','input','swipe',str(m),str(hi if direction==1 else lo),str(m),str(lo if direction==1 else hi),'300');time.sleep(.35)
 raise AssertionError('not visible: '+text)
def turn(q,expected,label):
 send_exact(q);node(expected);last_turn(expected,q);capture(label)
try:
 adb("reverse","tcp:"+str(port),"tcp:"+str(port))
 adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-workshop-generator066")
 adb("logcat","-c")
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");node("Ta wiadomość: standardowo");time.sleep(8)
 assert hits()==0 and fixture.calls==[],fixture.calls;capture("generator066-local-startup-zero")
 tap(node("Narzędzia i ustawienia"));online=locate_scroll(LABEL)
 assert hits()==0 and fixture.calls==[],fixture.calls;capture("generator066-explicit-online-ready")
 tap(online);node("QA warsztat gotowy");assert hits()==1;capture("generator066-explicit-online")
 tap(node("Czat"));node("Napisz wiadomość")
 turn("Sprawdz generator 3D","Workflow nie jest aktywny","generator066-disabled")
 turn("Zrob studyjny render krzesla w Blenderze","Przygotowałem receptę lokalnie","generator066-local-fallback")
 fixture.mode="active"
 turn("Sprawdz generator 3D","jest aktywny","generator066-active-check")
 turn("Zrob studyjny render krzesla w Blenderze","Zatwierdź zadanie poniżej","generator066-active-plan")
 assert hits()==1
 assert all(m=="GET" for m,_ in fixture.calls)
 assert not any("per_page=30" in path for _,path in fixture.calls)
 assert len([p for _,p in fixture.calls if p.endswith("/actions/workflows/creative.yml")])==4,fixture.calls
 print("PASS Android actual chat: disabled remote gives local recipe; exact named lookup detects active beyond first30; next plan only, no write/dispatch",fixture.calls)
finally:
 private("rm","-f","files/qa-workshop-generator066")
 adb("reverse","--remove","tcp:"+str(port))
 fixture.close()
