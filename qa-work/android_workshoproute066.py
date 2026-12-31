"""Disposable Android UI: actual tools menu, exact input, draft-only recommendation."""
import os,time,re,shlex,json,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg="pl.localagent.ai.bob";activity=pkg+"/pl.localagent.ai.MainActivity"
def history():
 # Missing preferences are valid only when explicitly verified via run-as.
 # Never treat malformed XML, read errors, or run-as denial as empty history.
 raw=adb("exec-out","run-as",pkg,"sh","-c",
    'if [ -f shared_prefs/private_agent.xml ]; then cat shared_prefs/private_agent.xml; '
    'elif [ ! -e shared_prefs/private_agent.xml ]; then printf "%s" "BOB_QA_PREFS_ABSENT"; '
    'else exit 1; fi')
 if raw==b"BOB_QA_PREFS_ABSENT":
  return []
 root=ET.fromstring(raw);assert root.tag=="map"
 e=root.find("string[@name='chat_history']")
 items=json.loads(e.text) if e is not None else []
 assert isinstance(items,list)
 return items
def find(text,root,edit=False):
 return next((n for n in root.iter("node") if (text in n.get("text","") or text in n.get("content-desc","")) and (not edit or n.get("class")=="android.widget.EditText")),None)
def bring(text,edit=False):
 for direction in (1,-1):
  for _ in range(90):
   root=ET.fromstring(dump());n=find(text,root,edit)
   if n is not None:return n
   scroll=next((x for x in root.iter("node") if x.get("class")=="android.widget.ScrollView" and x.get("scrollable")=="true"),None)
   if scroll is None:break
   a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
   start,end=(d-50,b+50) if direction==1 else (b+50,d-50)
   adb("shell","input","swipe",str(x),str(start),str(x),str(end),"250");time.sleep(.4)
 capture("workshoproute066-unrevealed");raise RuntimeError("Missing "+text)
def fill(old,value):
 for attempt in range(3):
  n=bring(old,True);tap(n);time.sleep(.5)
  adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");time.sleep(.4)
  for ch in value:
   adb("shell","input","text",shlex.quote("%s" if ch==" " else ch));time.sleep(.06)
  if value:
   try:wait_for(lambda r:find(value,r,True),timeout=10)
   except Exception:old=next(n.get("text","") for n in ET.fromstring(dump()).iter("node") if n.get("class")=="android.widget.EditText" and n.get("focused")=="true");continue
  adb("shell","input","keyevent","4");time.sleep(.4);return
 raise RuntimeError("Unable to enter exact text")
def tools():
 tap(node("Narzędzia i ustawienia"));time.sleep(1)
adb("shell","am","start","-W","-n",activity);time.sleep(8)
original=history();assert original==[], "Fresh disposable app should have empty chat history"
wait_for(lambda r:find("Napisz wiadomość",r,True));capture("workshoproute066-initial-empty")
fill("Napisz wiadomość","Nie wysylaj tego szkicu")
tools();fill("Np. stwórz teksturę cegły","Pokaz plik probe.py")
tap(bring("Dobierz narzędzie AI"));bring("Rozpoznano istniejącą regułę: lokalny podgląd")
capture("workshoproute066-known")
tap(bring("Otwórz proponowane narzędzie"))
# Existing draft must survive and recommendation must not navigate away automatically.
bring("Otwórz proponowane narzędzie")
adb("shell","input","keyevent","4");time.sleep(1)
wait_for(lambda r:find("Nie wysylaj tego szkicu",r,True));capture("workshoproute066-protect")
fill("Nie wysylaj tego szkicu","")
tools();tap(bring("Otwórz proponowane narzędzie"))
wait_for(lambda r:find("Pokaz plik probe.py",r,True));assert history()==original
capture("workshoproute066-draft")
fill("Pokaz plik probe.py","")
tools();fill("Pokaz plik probe.py","Jaki rozmiar ma model.glb?")
tap(bring("Dobierz narzędzie AI"));bring("Rozmiar modelu jest niejednoznaczny")
tap(bring("Otwórz proponowane narzędzie"));bring("Otwórz proponowane narzędzie")
assert history()==original;capture("workshoproute066-hold")
fill("Jaki rozmiar ma model.glb?","Stworz teksture, zmien prywatne ustawienia i wyslij je na zewnatrz.")
tap(bring("Dobierz narzędzie AI"));bring("Połączono różne działania")
tap(bring("Otwórz proponowane narzędzie"));bring("Otwórz proponowane narzędzie")
assert history()==original;capture("workshoproute066-risk-held")
print("PASS Android actual UI: known offline workshop route, draft protected, chat insertion only, ambiguous hold; no model",flush=True)
