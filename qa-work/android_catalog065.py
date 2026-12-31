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
def ask(q,expected,cat):
 send_exact(q);last_turn(expected,submitted=q)
 assert history()[-1]["anchor"]["category"]==cat
ask("Pokaz nowe polecenia","Wybierz temat nowych poleceń Boba 0.65.","batch65:menu")
n=len(history());tap(reveal_button("Rozmowa i tekst"));field("Pokaż polecenia 0.65 rozmowa");assert len(history())==n
capture("catalog065-menu")
tap(node("↑"));last_turn("Przykłady 0.65: Rozmowa i tekst.",submitted="Pokaż polecenia 0.65 rozmowa")
assert history()[-1]["anchor"]["category"]=="batch65:rozmowa"
n=len(history());tap(reveal_button("Wróć do zapisanego programu"));field("Wróć do programu koszt.html");assert len(history())==n
capture("catalog065-editable")
# Next exact request deliberately replaces the unsent draft through the UI.
ask("Znajdz polecenia do rutyny","Pasujące przykładowe polecenia: 4","search:rutyny")
n=len(history());tap(reveal_button("Uruchom wcześniej zapisaną rutynę"));field("Uruchom rutynę Przeglad");assert len(history())==n
capture("catalog065-search")
ask("Pokaz polecenia 0.64","Wybierz temat 20 nowych funkcji i poprawek Boba 0.64.","batch64:menu")
ask("Pokaz polecenia 0.64 do grafiki","Przykłady 0.64: Grafika i modele 3D.","batch64:grafika")
reveal_button("Zbuduj własny model 3D z części")
capture("catalog065-legacy")
print("PASS Android current 0.65 menu and group, non-executing editable examples, latest search, legacy 0.64",flush=True)
