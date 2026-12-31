"""Actual disposable Android catalog interaction; buttons copy text only."""
import os,time,re,json,xml.etree.ElementTree as ET
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def history():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def reveal_button(label):
 for _ in range(12):
  r=ET.fromstring(dump())
  found=next((n for n in r.iter("node") if n.get("class")=="android.widget.Button" and (n.get("text")==label or n.get("content-desc")==label)),None)
  if found is not None:return found
  scroll=next(n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+30),str(x),str(d-30),"450");time.sleep(1)
 raise AssertionError("catalog button not found: "+label)
def field(value):
 return wait_for(lambda r:next((n for n in r.iter("node") if n.get("class")=="android.widget.EditText" and n.get("text")==value),None),timeout=30)
def clear_prefilled_draft():
 # Catalog selection focuses the real EditText. Tapping the already-focused
 # Polish text can open Android's native spelling-suggestion popup and make
 # the shared input helper wait forever for a chat field hidden behind it.
 r=ET.fromstring(dump())
 if any(n.get("resource-id")=="android:id/suggestionWindowContainer" for n in r.iter("node")):
  adb("shell","input","keyevent","4");time.sleep(.4)
 def focused_edit(root):
  return next((n for n in root.iter("node") if n.get("class")=="android.widget.EditText" and n.get("focused")=="true"),None)
 edit=wait_for(focused_edit,timeout=20)
 if edit.get("text","") not in ("","Napisz wiadomość"):
  # No tap on populated text; use ordinary hardware keyboard selection/delete.
  adb("shell","input","keycombination","113","29")
  adb("shell","input","keyevent","67");time.sleep(.4)
  def empty(root):
   n=focused_edit(root)
   return n if n is not None and n.get("text","") in ("","Napisz wiadomość") else None
  try:wait_for(empty,timeout=8)
  except RuntimeError:
   current=wait_for(focused_edit,timeout=10).get("text","")
   adb("shell","input","keyevent","123")
   adb("shell","input","keyevent",*(["67"]*(len(current)+4)))
   wait_for(empty,timeout=10)
def ask(q,expected,cat):
 send_exact(q);last_turn(expected,submitted=q)
 assert history()[-1]["anchor"]["category"]==cat
ask("Pokaz nowe polecenia","Wybierz temat nowych poleceń Boba 0.66.","batch66:menu")
n=len(history());tap(reveal_button("Rozmowa, tekst i zadania"));field("Pokaż polecenia 0.66 rozmowa");assert len(history())==n
capture("catalog066-menu")
tap(node("↑"));last_turn("Przykłady 0.66: Rozmowa, tekst i zadania.",submitted="Pokaż polecenia 0.66 rozmowa")
assert history()[-1]["anchor"]["category"]=="batch66:rozmowa"
n=len(history());tap(reveal_button("Zapytaj o rzeczywiste funkcje internetu"));field("Możesz przeszukiwać internet");assert len(history())==n
capture("catalog066-editable")
# Next exact request deliberately replaces the unsent draft through the UI.
clear_prefilled_draft()
assert len(history())==n
ask("Znajdz polecenia do doboru narzedzi","Pasujące przykładowe polecenia: 2","search:doboru narzedzi")
n=len(history());tap(reveal_button("Przetestuj dobór narzędzi modelu"));field("Przetestuj dobór narzędzi modelu");assert len(history())==n
capture("catalog066-search")
clear_prefilled_draft()
assert len(history())==n
ask("Pokaz polecenia 0.65","Wybierz temat nowych poleceń Boba 0.65.","batch65:menu")
reveal_button("Rozmowa i tekst")
ask("Pokaz polecenia 0.64","Wybierz temat 20 nowych funkcji i poprawek Boba 0.64.","batch64:menu")
reveal_button("Grafika i modele 3D")
capture("catalog066-legacy")
print("PASS Android 0.66 catalog, inert editable controls and latest search, explicit 0.65/0.64",flush=True)
