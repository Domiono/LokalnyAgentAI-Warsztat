"""Actual Android chat and localhost synthetic GitHub REST exact lookup."""
import os,time,sys,json
from pathlib import Path
from android_controls import adb,node,capture,last_turn
from android_input065 import send_exact
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from workshop_fixture066 import LocalWorkshop
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";port=39862
fixture=LocalWorkshop(port);fixture.mode="disabled"
def private(*args):return adb("shell","run-as",pkg,*args)
def turn(q,expected,label):
 send_exact(q);node(expected);last_turn(expected,q);capture(label)
try:
 adb("reverse","tcp:"+str(port),"tcp:"+str(port))
 adb("shell","am","force-stop",pkg);private("mkdir","-p","files");private("touch","files/qa-workshop-generator066")
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 node("QA warsztat gotowy")
 turn("Sprawdz generator 3D","Workflow nie jest aktywny","generator066-disabled")
 turn("Zrob studyjny render krzesla w Blenderze","Przygotowałem receptę lokalnie","generator066-local-fallback")
 fixture.mode="active"
 turn("Sprawdz generator 3D","jest aktywny","generator066-active-check")
 turn("Zrob studyjny render krzesla w Blenderze","Zatwierdź zadanie poniżej","generator066-active-plan")
 assert all(m=="GET" for m,_ in fixture.calls)
 assert not any("per_page=30" in path for _,path in fixture.calls)
 assert len([p for _,p in fixture.calls if p.endswith("/actions/workflows/creative.yml")])==4,fixture.calls
 print("PASS Android actual chat: disabled remote gives local recipe; exact named lookup detects active beyond first30; next plan only, no write/dispatch",fixture.calls)
finally:
 private("rm","-f","files/qa-workshop-generator066")
 adb("reverse","--remove","tcp:"+str(port))
 fixture.close()
