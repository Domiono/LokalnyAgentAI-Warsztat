"""Inert native API35 disposable emulator gate. Never run on a user's device."""
import os,time,re,shlex,json,hashlib,base64,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
PKG="pl.localagent.ai.bob";ACT=PKG+"/pl.localagent.ai.MainActivity";KEY="conversation_suspended073_HOLD"
ACTIVE="local_goal_pilot_active070_HOLD";RUN="local_goal_pilot070_native_HOLD";FRAME="conversation_frame070_HOLD"
OLD="Napisz opis fikcyjnego ogrodu po zmroku."
CLAR="Rozwin ten opis, dodajac zakonczenie."
BODY="Szkic.png ma dokladnie 23 x 11 pikseli i Towar.csv ma dokladnie 3 rekordy"
raw=json.loads((Path(__file__).parent/"locked-stage4.json").read_text())
FILES={n:base64.b64decode(v["base64"]) for n,v in raw["files"].items()}
assert all(hashlib.sha256(b).hexdigest()==raw["files"][n]["sha256"] for n,b in FILES.items())
def prefs(allow_missing=False):
 for i in range(12):
  r=subprocess.run(["adb","exec-out","run-as",PKG,"cat","shared_prefs/private_agent.xml"],capture_output=True,timeout=40)
  try:
   if r.returncode:raise ValueError("read")
   p=ET.fromstring(r.stdout);assert p.tag=="map";return p
  except (ET.ParseError,ValueError):
   if allow_missing:
    x=subprocess.run(["adb","shell","run-as",PKG,"test","-e","shared_prefs/private_agent.xml"],capture_output=True,timeout=30)
    if x.returncode==1 and not x.stdout.strip() and not x.stderr.strip():return None
   if i==11:raise
   time.sleep(.5)
 raise AssertionError("unreachable")
def item(k):
 a=prefs().find(f"string[@name='{k}']")
 return None if a is None else json.loads(a.text)
def history():return item("chat_history") or []
def entries():
 q=item(KEY)
 if q is None:return []
 assert set(q)=={"format","payload","mac"} and len(q["mac"])==64
 return q["payload"]["entries"]
def reads():
 return [x.decode().split("QA_SOURCE_READ ",1)[1] for x in adb("logcat","-d","-s","BobSuspend073:I").splitlines() if b"QA_SOURCE_READ " in x]
def bounds(n):return tuple(map(int,re.findall(r"\d+",n.get("bounds",""))))
def exact_visible(r,text):
 ns=[n for n in r.iter("node") if n.get("package")==PKG and n.get("text","").casefold()==text.casefold() and (lambda a,b,c,d:c>a and d>b)(*bounds(n))]
 return ns[0] if len(ns)==1 else None
def reveal(text):
 # Try both directions, within actual visible package viewport; stop unchanged.
 for direction in (1,-1):
  old=None
  for _ in range(12):
   r=ET.fromstring(dump());n=exact_visible(r,text)
   if n is not None:return n
   visible=[n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView" and n.get("package")==PKG and n.get("scrollable")=="true"]
   if len(visible)!=1:break
   a,b,c,d=bounds(visible[0]);signature=tuple((n.get("text"),n.get("bounds")) for n in r.iter("node"))
   if signature==old:break
   old=signature;x=(a+c)//2;low=b+(d-b)//4;high=b+(d-b)*3//4
   if high-low<24:break
   start,end=(low,high) if direction==1 else (high,low)
   adb("shell","input","swipe",str(x),str(start),str(x),str(end),"400");time.sleep(.5)
 capture("suspension-unrevealed");raise RuntimeError("UI not found "+text)
def exact(text):return wait_for(lambda r:exact_visible(r,text))
def click(text):tap(reveal(text))
def menu(label):tap(node("Narzędzia i ustawienia"));click(label)
def composer(r):
 nodes=[n for n in r.iter("node") if n.get("package")==PKG and n.get("class")=="android.widget.EditText" and not n.get("content-desc")]
 return nodes[0] if len(nodes)==1 else None
def draft(value):return wait_for(lambda r:(n if (n:=composer(r)) is not None and n.get("text")==value else None))
def empty():return wait_for(lambda r:(n if (n:=composer(r)) is not None and n.get("text") in ("","Napisz wiadomość") else None))
def input_field(label=None):
 return wait_for(lambda r:composer(r) if label is None else next((n for n in r.iter("node") if n.get("package")==PKG and n.get("class")=="android.widget.EditText" and n.get("content-desc")==label),None))
def type_exact(value,label=None):
 n=input_field(label);tap(n);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");time.sleep(.3)
 for i in range(0,len(value),12):
  adb("shell","input","text",shlex.quote(value[i:i+12].replace(" ","%s")));time.sleep(.25)
 if label is None:return draft(value)
 return wait_for(lambda r:next((n for n in r.iter("node") if n.get("content-desc")==label and n.get("text")==value),None))
def clear_composer():
 tap(input_field());adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");empty()
def tree_uri():
 return prefs().findtext("string[@name='tree']")
def project(name):
 # Real SAF user selection only. Navigate bounded visible DocumentsUI controls.
 def trigger(r):
  for n in r.iter("node"):
   if n.get("package")==PKG and n.get("text","").startswith("Projekt:"):return ("direct",n)
   if n.get("package")==PKG and n.get("content-desc")=="Projekt i model rozmowy":return ("compact",n)
 mode,n=wait_for(trigger,timeout=35)
 if mode=="compact":tap(n);n=node("Projekt:")
 tap(n)
 wait_for(lambda r:any("documentsui" in n.get("package","") for n in r.iter("node")))
 for _ in range(12):
  r=ET.fromstring(dump());ns=list(r.iter("node"))
  # The picker may open in last used directory. Click the explicit target folder if visible.
  direct=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text")==name),None)
  if direct is not None:
   tap(direct);time.sleep(1)
   use=wait_for(lambda x:next((n for n in x.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None),timeout=30)
   tap(use);tap(wait_for(lambda x:next((n for n in x.iter("node") if n.get("text","").upper()=="ALLOW" and n.get("enabled")=="true"),None),timeout=30))
   break
  # Navigate to Documents from the visible breadcrumbs/roots, never use a fabricated grant.
  docs=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text")=="Documents" and n.get("clickable")=="true"),None)
  if docs is None:docs=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text")=="Documents"),None)
  if docs is not None:tap(docs);time.sleep(1);continue
  storage=next((n for n in ns if "documentsui" in n.get("package","") and n.get("text","") in ("Internal storage","Pixel 2","sdk_gphone64_x86_64")),None)
  if storage is not None:tap(storage);time.sleep(1);continue
  roots=next((n for n in ns if "documentsui" in n.get("package","") and n.get("content-desc","") in ("Show roots","Open navigation drawer","Navigate up")),None)
  if roots is not None:tap(roots);time.sleep(1);continue
  capture("picker-unresolved");raise AssertionError("cannot navigate real SAF picker")
 else:raise AssertionError("bounded project picker navigation exhausted")
 wait_for(lambda r:any(n.get("package")==PKG and n.get("class")=="android.widget.EditText" for n in r.iter("node")),timeout=35)
 for _ in range(20):
  if tree_uri() and name in tree_uri():break
  time.sleep(.5)
 else:raise AssertionError("persisted SAF scope not updated")
 print("PASS real persisted SAF project",name,flush=True)
PROFILE="bielik-15b-chat.gguf"
def seed_profile():
 adb("shell","am","force-stop",PKG);p=prefs(allow_missing=True)
 if p is None:p=ET.Element("map");adb("shell","run-as",PKG,"mkdir","-p","shared_prefs")
 assert p.find("string[@name='chat_history']") is None or json.loads(p.findtext("string[@name='chat_history']"))==[]
 assert p.find("string[@name='selected_model']") is None and p.find("string[@name='tree']") is None
 ET.SubElement(p,"string",name="selected_model").text=PROFILE
 cmd="run-as "+PKG+" sh -c "+shlex.quote("cat > shared_prefs/private_agent.xml")
 r=subprocess.run(["adb","shell",cmd],input=ET.tostring(p,encoding="utf-8",xml_declaration=True),capture_output=True,timeout=30)
 assert r.returncode==0 and not r.stdout and not r.stderr
 adb("shell","am","start","-W","-n",ACT);time.sleep(6)
 assert prefs().findtext("string[@name='selected_model']")==PROFILE and history()==[]
 print("PASS fresh synthetic selected missing Bielik only; no history injected",flush=True)
def exact_positive_dialog(title,label):
 def choose(r):
  ns=list(r.iter("node"))
  t=[n for n in ns if n.get("package")==PKG and n.get("text","").casefold()==title.casefold() and n.get("class")=="android.widget.TextView"]
  b=[n for n in ns if n.get("package")==PKG and n.get("resource-id")=="android:id/button1" and n.get("text","").casefold()==label.casefold() and n.get("enabled")=="true" and n.get("clickable")=="true"]
  return b[0] if len(t)==1 and len(b)==1 else None
 return wait_for(choose,timeout=35)
def open_queue():
 menu("Doprecyzowanie rozmowy (test)");click("Wstrzymane polecenia")
 node("Wstrzymane polecenia:")
def suspend(old):
 send_exact(old);last_turn("Nie mam teraz dostępnego modelu tekstowego.",submitted=old);before=history();count=reads()
 send_exact(CLAR);node("Nowe zadanie czy wracamy do przerwanego polecenia?");draft(CLAR)
 click("Wstrzymaj i przejdź do nowego odczytu");type_exact(BODY,"Warunki nowego lokalnego odczytu")
 click("Sprawdź zakres i wstrzymaj polecenie");node("Przerwane polecenie wstrzymane");draft(BODY)
 assert history()==before and reads()==count and item(FRAME) is None
 queue=entries();assert len(queue)==1 and queue[0]["user_sha"]==hashlib.sha256(old.encode()).hexdigest() and queue[0]["clarification_sha"]==hashlib.sha256(CLAR.encode()).hexdigest()
 assert old not in json.dumps(queue) and CLAR not in json.dumps(queue);capture("suspension-queued")
 return before,queue
for name in ("BobQA","BobQA2"):
 data="/sdcard/Documents/"+name;adb("shell","mkdir","-p",data)
 for n,b in FILES.items():
  f=OUT/(name+"-"+n);f.write_bytes(b);adb("push",str(f),data+"/"+n)
adb("shell","cmd","connectivity","airplane-mode","enable");adb("shell","svc","wifi","disable");adb("shell","svc","data","disable")
assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1" and adb("shell","settings","get","global","wifi_on").strip()==b"0"
adb("shell","am","start","-W","-n",ACT);time.sleep(5);seed_profile();project("BobQA")
assert b".gguf" not in adb("shell","run-as",PKG,"ls","files")
menu("Plan lokalny (test)");click("Włącz");click("Zamknij")
menu("Doprecyzowanie rozmowy (test)");click("Włącz")
adb("logcat","-c");before,queue=suspend(OLD);assert reads()==[]
click("Przejrzyj nowy plan lokalny");click("Tylko aktualne warunki (bez osobnego celu)")
wait_for(lambda r:next((n for n in r.iter("node") if n.get("content-desc")=="Warunki porównania" and n.get("text")==BODY),None))
click("Pokaż plan");node("Odczytać te pliki?")
assert reads()==[] and history()==before and entries()==queue and item(ACTIVE) is None
click("Uruchom lokalnie");last_turn("Warunki: 2 spełnionych, 0 niespełnionych.",submitted=BODY)
h=history();assert h[:-2]==before and h[-1]["anchor"]["kind"]=="local_read_pilot070" and h[-1]["anchor"]["status"]=="verified"
a=item(ACTIVE);r=item(RUN);assert a and r and r["payload"]["phase"]=="done"
assert [x["result"]["evidence"]["criterion_met"] for x in r["payload"]["steps"] if "criterion_met" in x["result"]["evidence"]]==[True,True]
assert sorted(reads())==sorted(["Szkic.png"]*3+["Towar.csv"]*3)
assert entries()==queue;capture("suspension-independent-read")
adb("shell","am","force-stop",PKG);adb("shell","am","start","-W","-n",ACT);time.sleep(5)
assert history()==h and entries()==queue and item(ACTIVE)==a and item(RUN)==r
empty();open_queue();click("Przywróć polecenie 1 do pola");node("Nie potwierdziłem zakresu wstrzymanego polecenia")
assert history()==h and entries()==queue and item(ACTIVE)==a and item(RUN)==r;empty()
click("Odrzuć bieżący zapisany odczyt");confirm=exact_positive_dialog("Odrzucić zapisany odczyt?","Odrzuć");assert history()==h and entries()==queue and item(ACTIVE)==a and item(RUN)==r;tap(confirm)
node("Wstrzymane polecenia: 1");assert item(ACTIVE) is None and item(RUN) is None and history()==h and entries()==queue
# Actual owner switch hides the old item; project return does not recreate a new frame.
project("BobQA2");menu("Doprecyzowanie rozmowy (test)");click("Wstrzymane polecenia")
node("Nie ma wstrzymanych poleceń w tym projekcie.");assert entries()==queue and history()==h
project("BobQA");open_queue();node("Wstrzymane polecenia: 1")
# Existing unsent user draft is never replaced by restoration.
type_exact("Nowa notatka niezalezna");open_queue()
click("Przywróć polecenie 1 do pola");node("Pole musi być puste");draft("Nowa notatka niezalezna")
assert history()==h and entries()==queue;clear_composer();open_queue()
click("Przywróć polecenie 1 do pola");draft(OLD);node("Polecenie w polu")
assert item(KEY) is None and history()==h and len(reads())==6;capture("suspension-restored-editor")
# No second restoration offered; old callback replay also covered in JVM.
menu("Doprecyzowanie rozmowy (test)");exact("Zamknij")
assert not any(n.get("text")=="Wstrzymane polecenia" for n in ET.fromstring(dump()).iter("node"));click("Zamknij")
draft(OLD);assert history()==h
# Actual privacy reset and clear each erase a new suspended metadata reference.
suspend("Napisz opowiesc o dwoch zegarach.");send_exact("Zresetuj kontekst rozmowy")
wait_for(lambda _:item(KEY) is None and any(x.get("context_reset") for x in history()))
suspend("Napisz opowiesc o szklanej lodce.");menu("Wyczyść historię rozmowy");clear_before=history();confirm=exact_positive_dialog("Wyczyścić rozmowę?","Wyczyść");assert history()==clear_before and len(entries())==1;tap(confirm)
wait_for(lambda _:item(KEY) is None and history()==[])
for name in ("BobQA","BobQA2"):
 for n,b in FILES.items():assert adb("exec-out","cat","/sdcard/Documents/"+name+"/"+n)==b
assert len(reads())==6
assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
assert b".gguf" not in adb("shell","run-as",PKG,"ls","files")
out=OUT/"native-runtime";out.mkdir(exist_ok=True)
(out/"suspension.txt").write_text(json.dumps({"actual_reads":reads(),"exact_reviewed_criteria":[True,True],"old_draft_restored_to_editor_only":True,"current_read_kept_until_explicit_discard":True,"same_project_scope_only":True,"foreign_owner_hidden":True,"nonempty_editor_preserved":True,"restart_retained":True,"one_use":True,"reset_erase":True,"clear_erase":True,"all_source_bytes_identical":True,"no_model_weights":True,"airplane_mode":True,"locked_input_sha":hashlib.sha256((Path(__file__).parent/"locked-stage4.json").read_bytes()).hexdigest()},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
capture("suspension-cleared")
print("PASS actual Android suspension, separate new PNG/CSV read, restart/owner/editor guard, one-use restoration, reset+clear, original files exact")
