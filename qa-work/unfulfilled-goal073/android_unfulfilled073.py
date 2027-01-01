"""Actual disposable API35 UI; no model weights, no inference, no external network."""
import os,time,json,hashlib,io,zipfile,struct,subprocess,shlex,re,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
from unfulfilled_goal073 import NOTICE,MISSING
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").strip()==b"emulator-5554"
pkg="pl.localagent.ai.bob";activity=pkg+"/pl.localagent.ai.MainActivity";PROFILE="bielik-15b-chat.gguf"
def sha(b):return hashlib.sha256(b).hexdigest()
def typed(q):return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c)).replace("„",'"').replace("”",'"')
def prefs(allow_missing=False):
 for i in range(12):
  r=subprocess.run(["adb","exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml"],capture_output=True,timeout=40)
  try:
   if r.returncode:raise ValueError("read")
   p=ET.fromstring(r.stdout);assert p.tag=="map";return p
  except (ET.ParseError,ValueError):
   if allow_missing:
    x=subprocess.run(["adb","shell","run-as",pkg,"test","-e","shared_prefs/private_agent.xml"],capture_output=True,timeout=30)
    if x.returncode==1 and not x.stdout.strip() and not x.stderr.strip():return None
   if i==11:raise
   time.sleep(.5)
 raise AssertionError("unreachable")
def history():
 p=prefs();return json.loads(p.findtext("string[@name='chat_history']","[]"))
def tree():
 p=prefs();return p.findtext("string[@name='tree']")
def current_project():return sha(tree().encode()) if tree() else "none"
def restart():
 adb("shell","am","force-stop",pkg);adb("shell","am","start","-W","-n",activity);time.sleep(6)
def files():
 names=adb("shell","run-as",pkg,"find","files","-type","f").decode().splitlines()
 assert not any(n.lower().endswith((".gguf",".gguf.part")) for n in names)
 return sorted(n for n in names if "/chat-previews/" in n)
def seed_profile():
 # Fresh disposable app only, no raw model/keys, no user history injection.
 adb("shell","am","force-stop",pkg);p=prefs(allow_missing=True)
 if p is None:p=ET.Element("map");adb("shell","run-as",pkg,"mkdir","-p","shared_prefs")
 assert p.find("string[@name='chat_history']") is None or json.loads(p.findtext("string[@name='chat_history']"))==[]
 assert p.find("string[@name='selected_model']") is None and p.find("string[@name='tree']") is None
 ET.SubElement(p,"string",name="selected_model").text=PROFILE
 cmd="run-as "+pkg+" sh -c "+shlex.quote("cat > shared_prefs/private_agent.xml")
 r=subprocess.run(["adb","shell",cmd],input=ET.tostring(p,encoding="utf-8",xml_declaration=True),capture_output=True,timeout=30)
 assert r.returncode==0 and not r.stdout and not r.stderr
 restart();assert prefs().findtext("string[@name='selected_model']")==PROFILE and history()==[] and not files()
 label="Model: Bielik 1,5B (polska rozmowa, Apache 2.0) · niepobrany"
 def find(r):
  for n in r.iter("node"):
   if n.get("text","").startswith(label):return ("direct",n)
   if n.get("content-desc")=="Projekt i model rozmowy":return ("compact",n)
 mode,n=wait_for(find,timeout=35)
 if mode=="compact":tap(n);node(label);tap(node("Zamknij"))
 print("PASS synthetic selected Bielik visible, no downloaded model",flush=True)
def reveal(text):
 for direction in (False,True):
  for _ in range(10):
   r=ET.fromstring(dump())
   hit=next((n for n in reversed(list(r.iter("node"))) if n.get("package")==pkg and text in n.get("text","")),None)
   if hit is not None:return hit
   sv=next(n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.ScrollView")
   a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2;margin=min(90,max(25,(d-b)//5))
   start,end=(b+margin,d-margin) if direction else (d-margin,b+margin)
   adb("shell","input","swipe",str(x),str(start),str(x),str(end),"450");time.sleep(.7)
 capture("unfulfilled-unrevealed");raise AssertionError("fresh response not visible")
proof=[]
def send(q,expected,label,*,goal=None,depth=None,artifact=False,absent=False):
 q=typed(q);assert q.isascii();before=history();old_files=files();send_exact(q)
 for _ in range(120):
  rows=history()
  if rows!=before and len(rows)==min(40,len(before)+2) and rows[:-2]==before[-38:] and rows[-2].get("role")=="user" and rows[-2].get("content")==q and rows[-1].get("role")=="assistant":
   row=rows[-1];assert expected in row.get("content",""),(label,row);break
  time.sleep(1)
 else:capture(label+"-missing");raise AssertionError("no fresh persisted exact pair")
 # Exact current persisted response plus real visible UI; old repeated bubble cannot satisfy persisted assertion.
 reveal(expected);last_turn(expected,submitted=q);capture(label)
 if goal is not None:
  goal=typed(goal);wanted={"kind":"interrupted_generation","unmet_goal073":{"project":current_project(),"goal_sha":sha(goal.encode()),"turn_sha":sha(q.encode()),"status":"needs_design","depth":depth}}
  assert row.get("anchor")==wanted and goal not in json.dumps(wanted,ensure_ascii=False),row
  if depth:assert goal in row["content"]
 elif not artifact:
  assert "unmet_goal073" not in (row.get("anchor") or {}),row
 if not artifact:
  assert not any(row.get(k) for k in ("archive","image","url","result_url","material_id")) and files()==old_files,row
 if absent:assert "Nie mam teraz dostępnego modelu tekstowego" in row["content"] and (row.get("anchor") or {}).get("kind")=="interrupted_generation"
 proof.append({"label":label,"actual_input":q,"answer":row["content"],"anchor":row.get("anchor"),"artifact":artifact,"scope":current_project(),"new_persisted_pair":True,"visible":True,"model_files_absent":True})
 print("PASS actual Android unfulfilled goal",label,flush=True)
 return row
def select_project(name):
 # Real SAF user selection only. Navigate bounded visible DocumentsUI controls.
 def trigger(r):
  for n in r.iter("node"):
   if n.get("package")==pkg and n.get("text","").startswith("Projekt:"):return ("direct",n)
   if n.get("package")==pkg and n.get("content-desc")=="Projekt i model rozmowy":return ("compact",n)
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
 wait_for(lambda r:any(n.get("package")==pkg and n.get("class")=="android.widget.EditText" for n in r.iter("node")),timeout=35)
 for _ in range(20):
  if tree() and name in tree():break
  time.sleep(.5)
 else:raise AssertionError("persisted SAF scope not updated")
 print("PASS real persisted SAF project",name,flush=True)
def clear_dialog_button(r):
 ns=list(r.iter("node"))
 title=[n for n in ns if n.get("package")==pkg and n.get("text","").casefold()=="wyczyścić rozmowę?".casefold() and n.get("class")=="android.widget.TextView"]
 buttons=[n for n in ns if n.get("package")==pkg and n.get("resource-id")=="android:id/button1" and n.get("class")=="android.widget.Button" and n.get("text","").casefold()=="wyczyść".casefold() and n.get("enabled")=="true" and n.get("clickable")=="true"]
 return buttons[0] if len(title)==1 and len(buttons)==1 else None
def clear_dialog_diagnostic(label):
 # Actual synthetic QA control metadata only, bounded even if wrong screen.
 try:
  r=ET.fromstring(dump())
  ns=list(r.iter("node"))
  rows=[]
  for n in ns:
   if n.get("package")!=pkg:continue
   if n.get("class") not in ("android.widget.Button","android.widget.TextView"):continue
   row={k:n.get(k,"")[:120] for k in ("resource-id","class","text","enabled","clickable","bounds")}
   if len(rows)<24:rows.append(row)
  print("CLEAR_DIALOG_QA "+json.dumps({"stage":label,"controls":rows,"total_nodes":len(ns)},ensure_ascii=False),flush=True)
 except Exception as e:
  print("CLEAR_DIALOG_QA "+json.dumps({"stage":label,"diagnostic_error":type(e).__name__}),flush=True)
def clear_history():
 before=history();assert before and before[-1].get("anchor",{}).get("unmet_goal073",{}).get("status")=="needs_design"
 tap(node("Narzędzia i ustawienia"));reveal("Wyczyść historię rozmowy");tap(node("Wyczyść historię rozmowy"))
 try:
  confirm=wait_for(clear_dialog_button,timeout=30)
  assert history()==before,"history changed before explicit positive confirmation"
  print("PASS exact clear dialog title and enabled clickable positive control; prior history unchanged",flush=True)
  clear_dialog_diagnostic("before-confirm")
 except Exception:
  clear_dialog_diagnostic("missing-or-invalid-confirm");raise
 tap(confirm)
 tap(node("Czat"));assert history()==[]
 print("PASS actual clear history",flush=True)
def verify_table(row):
 name=row.get("archive");assert isinstance(name,str) and re.fullmatch(r"[a-f0-9]{64}\.zip",name),row
 raw=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert sha(raw)==name[:-4]
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert set(z.namelist())=={"model.glb","preview.png","recipe.json","report.json"} and z.testzip() is None
  glb=z.read("model.glb");report=json.loads(z.read("report.json"));recipe=json.loads(z.read("recipe.json"))
  assert glb[:4]==b"glTF" and struct.unpack_from("<I",glb,8)[0]==len(glb) and report["triangles"]>0 and report["parts"]==9 and recipe["name"]=="table"
  return {"zip_sha":sha(raw),"glb_sha":sha(glb),"glb_bytes":len(glb),"parts":report["parts"],"triangles":report["triangles"]}
# Device is a new disposable emulator. Keep radio off for entire fixture.
adb("shell","cmd","connectivity","airplane-mode","enable");adb("shell","svc","wifi","disable");adb("shell","svc","data","disable")
assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
assert adb("shell","settings","get","global","wifi_on").strip()==b"0"
adb("shell","am","start","-W","-n",activity);time.sleep(6);seed_profile()
for n in ("BobQAOne","BobQATwo"):
 adb("shell","mkdir","-p","/sdcard/Documents/"+n)
 f=OUT/(n+"-keep.txt");f.write_bytes(("synthetic "+n+"\n").encode());adb("push",str(f),"/sdcard/Documents/"+n+"/keep.txt")
screenshot="zrób model 3d domu"
send(screenshot,NOTICE,"screenshot-goal",goal=screenshot,depth=0)
send("dopracuj","Nadal chodzi o polecenie","screenshot-follow",goal=screenshot,depth=1)
restart()
send("kontynuuj","Nadal chodzi o polecenie","restart-follow",goal=screenshot,depth=2)
send('co to znaczy "dalszego dopracowania" ?', "dodatkowego modelowania","legacy-explain",goal=screenshot,depth=3)
# New independent quoted question cannot inherit the unmet geometry goal.
send('"dopracuj" to slowo, co znaczy?', "Nie mam teraz dostępnego modelu tekstowego","quoted-new",absent=True)
select_project("BobQAOne")
g="stworz model 3d wiaduktu"
send(g,NOTICE,"project-a-goal",goal=g,depth=0)
select_project("BobQATwo")
send("dopracuj",MISSING,"project-switch")
send("przygotuj model 3d mlyna",NOTICE,"project-b-goal",goal="przygotuj model 3d mlyna",depth=0)
clear_history()
send("dopracuj",MISSING,"after-clear")
# New explicitly supported preset must still produce a real new GLB.
send("zrob model 3d domu",NOTICE,"before-new-table",goal="zrob model 3d domu",depth=0)
row=send("zrob model 3d stolu","Utworzyłem rzeczywisty GLB lokalnie","new-table",artifact=True)
table=verify_table(row)
media=files();assert len(media)==2 and any(n.endswith(row["archive"]) for n in media) and any(n.endswith(row.get("image","<absent>")) for n in media),media
for n in ("BobQAOne","BobQATwo"):assert adb("exec-out","cat","/sdcard/Documents/"+n+"/keep.txt")==("synthetic "+n+"\n").encode()
assert prefs().findtext("string[@name='selected_model']")==PROFILE and adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
assert not any("llama-server" in line for line in adb("shell","ps","-A").decode().splitlines())
out=OUT/"native-runtime";out.mkdir(exist_ok=True)
(out/"unfulfilled-continuity.txt").write_text(json.dumps({"actual_cases":proof,"table":table,"same_project_bytes":True,"airplane_mode":True,"no_model_weights":True,"no_engine_process":True,"no_inference_claim":True,"ascii_input_note":"Native adb input exact ASCII transliteration of Polish; exact accented phrase independently tested on host and JVM."},ensure_ascii=False,indent=2)+"\n")
print("PASS native Android unfulfilled continuity, restart/explanation/current SAF scope/clear/independent quote/new actual GLB; no model or external network",flush=True)
