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
def clear_history():
 tap(node("Narzędzia i ustawienia"));reveal("Wyczyść historię rozmowy");tap(node("Wyczyść historię rozmowy"))
 tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text")=="Wyczyść" and n.get("enabled")=="true"),None),timeout=30))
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
# Inline-specific fixture: manually typed plans, no model authority or injected history.
GOAL="zrób model 3d dwuczęściowego podestu"
BUTTON="Doprecyzuj lokalny model 3D"
FORM="Nie mam jeszcze sprawdzonego planu z opisu."
REVIEW="To Twój ręcznie zatwierdzany plan, nie automatycznie odczytany opis."
PREVIEW="Zweryfikowana geometria modelu 3D w rozmowie"
SAVED="Zapisano zatwierdzony ręcznie GLB i sprawdzono dokładne bajty."
PLAN=json.loads((Path(__file__).parent/'synthetic_stack-ui-form.json').read_text())
GOLD="23382865dc5d29669f0681c8cb1c5b3947745d68eddd29565b8067e047825bfc"
TRACE=[]
def snap():return ET.fromstring(dump())
def bbox(n):return list(map(int,re.findall(r"\d+",n.get("bounds",""))))
def visible(n):
 b=bbox(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def find(r,label,kind=None,part=None):
 if part:
  rows=[q for q in r.iter("node") if any(x.get("text")==part for x in q.findall("node"))]
  if len(rows)!=1:return None
  r=rows[0]
 hits=[n for n in r.iter("node") if visible(n) and n.get("package")==pkg and (kind is None or n.get("class")==kind) and (n.get("content-desc")==label or n.get("text")==label)]
 return hits[0] if len(hits)==1 else None
def locate(label,kind=None,part=None,scroll=True):
 n=find(snap(),label,kind,part)
 if n is not None:return n
 if scroll:
  # Existing chat ScrollView only, bounded swipes in both directions. Never guess a repeated field.
  for down in (True,False):
   for _ in range(24):
    r=snap();rows=[q for q in r.iter("node") if q.get("package")==pkg and q.get("class")=="android.widget.ScrollView" and visible(q)]
    if len(rows)!=1:break
    x,y,x2,y2=bbox(rows[0]);a=y+(y2-y)//5;b=y+4*(y2-y)//5
    adb("shell","input","swipe",str((x+x2)//2),str(b if down else a),str((x+x2)//2),str(a if down else b),"350");time.sleep(.4)
    n=find(snap(),label,kind,part)
    if n is not None:return n
 capture("inline-unresolved");raise AssertionError(("field not uniquely visible",label,part))
def assert_absent(*labels):
 # Inspect actual visible UI at both scroll ends. Repeated identical viewports
 # prove a bound; exhausting swipes without stable endpoint is a HOLD.
 def check(r):
  for n in r.iter("node"):
   if visible(n) and n.get("package")==pkg:
    assert n.get("text") not in labels and n.get("content-desc") not in labels,("stale visible control",n.get("text"),n.get("content-desc"))
 for down in (True,False):
  prev=None;stable=0
  for _ in range(28):
   r=snap();check(r);sv=[n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView" and n.get("package")==pkg and visible(n)]
   if not sv:break
   assert len(sv)==1,"ambiguous chat scrolling context"
   key=ET.tostring(r);stable=stable+1 if key==prev else 0;prev=key
   if stable>=2:break
   x,y,x2,y2=bbox(sv[0]);a=y+(y2-y)//5;b=y+4*(y2-y)//5
   adb("shell","input","swipe",str((x+x2)//2),str(b if down else a),str((x+x2)//2),str(a if down else b),"350");time.sleep(.4)
  else:raise AssertionError("could not establish stale-control absence at viewport ends")
def click(label):tap(locate(label));time.sleep(.35)
def value_text(x):return str(int(x)) if isinstance(x,(int,float)) and x==int(x) else str(x)
def spelling_popup(r):
 # Exactly the observed app-owned Android spellcheck window, not any arbitrary dialog.
 nodes=list(r.iter("node"));visible_nodes=[n for n in nodes if visible(n)]
 if not visible_nodes or any(n.get("package")!=pkg or n.get("class")=="android.widget.EditText" for n in visible_nodes):return False
 if len([n for n in visible_nodes if n.get("class")=="android.widget.ListView"])!=1:return False
 for label in ("ADD TO DICTIONARY","DELETE"):
  hits=[n for n in visible_nodes if n.get("class")=="android.widget.TextView" and n.get("text")==label and n.get("clickable")=="true" and n.get("enabled")=="true"]
  if len(hits)!=1:return False
 return True
def name_focus_after_tap(r,label,part,before):
 if label!="Nazwa części" or part is not None or not spelling_popup(r):return r
 # Observed popup only: no suggestion/dictionary/delete click. Dismiss once, require same unique field already focused and exact prior text.
 capture("inline-name-spelling-popup")
 adb("shell","input","keyevent","4");time.sleep(.4);after=snap()
 q=find(after,label,"android.widget.EditText",part)
 focused=[n for n in after.iter("node") if n.get("class")=="android.widget.EditText" and n.get("focused")=="true"]
 assert q is not None and len(focused)==1 and q is focused[0] and q.get("text")==before,("name popup dismissal did not recover exact focus",label,part)
 TRACE.append({"field":label,"part":part,"event":"one_exact_spelling_popup_dismissed","before":sha(before.encode()),"focus":True});return after
def enter(label,value,part=None):
 value=value_text(value);kind="android.widget.EditText";n=locate(label,kind,part);assert n.get("enabled")=="true"
 if n.get("text")==value:return
 before=n.get("text");tap(n);time.sleep(.3);actual_tree=name_focus_after_tap(snap(),label,part,before);focused=[q for q in actual_tree.iter("node") if q.get("class")==kind and q.get("focused")=="true"]
 assert len(focused)==1 and (focused[0].get("content-desc")==label or label=="Napisz wiadomość"),("focus mismatch",label,part)
 assert focused[0].get("text")==before,("before mismatch",label,part)
 adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67")
 if value:adb("shell","input","text",shlex.quote(value))
 time.sleep(.3)
 focused=[q for q in snap().iter("node") if q.get("class")==kind and q.get("focused")=="true"]
 assert len(focused)==1 and focused[0].get("text","") in ({value} if value else {"","Napisz wiadomość"}),("actual typed text mismatch",label,value)
 TRACE.append({"field":label,"part":part,"before":sha((before or "").encode()),"after":sha(value.encode()),"focus":True})
 adb("shell","input","keyevent","4");time.sleep(.4)
 actual=locate(label,kind,part).get("text","");assert actual in ({value} if value else {"","Napisz wiadomość"}),(label,value,actual)
def pick(label,choice,part=None):
 n=locate(label,"android.widget.Spinner",part);tap(n)
 def opt(r):
  hits=[q for q in r.iter("node") if visible(q) and q.get("text")==choice and q.get("enabled")=="true"]
  return hits[0] if len(hits)==1 else None
 tap(wait_for(opt,timeout=10));assert any(q.get("text")==choice for q in locate(label,"android.widget.Spinner",part).iter("node"))
def coords(label,values,part=None):
 for a,v in zip("XYZ",values):enter(label+" "+a+" (cm)",v,part)
def component(c,wrong=False):
 enter("Nazwa części",c["name"]);coords("Położenie części",c["origin_cm"]);coords("Punkt obrotu części",c["pivot_cm"]);click("Ustaw i dodaj część");f=c["form"]
 for i,p in enumerate(f["parts"]):
  row="Bryła początkowa" if i==0 else "Kolejna bryła"
  if i:
   click("Dodaj bryłę");pick("Działanie",{"intersection":"Zostaw część wspólną"}[p["op"]],row)
  for a,v in zip("ABC",p["dimensions_cm"]):enter("Wymiar "+a+" (cm)",v,row)
  coords("Środek",p["center_cm"],row)
  if "rotation" in p:
   r=p["rotation"];pick("Obrót bryły",r["axis"].upper(),row);enter("Kąt z kierunkiem (stopnie)",r["degrees"],row);coords("Lokalny punkt osi przed obrotem",r["pivot_cm"],row)
 for label,v in zip(("Czerwony","Zielony","Niebieski","Metaliczność","Szorstkość"),f["material"]):enter(label+" (%)",v)
 coords("Najniższy punkt",f["min_cm"]);coords("Najwyższy punkt",f["max_cm"]);enter("Liczba otworów przelotowych",f["holes"])
 # One center ray on each part: choose all locked checks for exact golden, using direct incremental row ordinal only if visible unique parent proves it.
 for i,q in enumerate(f["checks"]):
  if i:click("Dodaj warunek pomiaru")
  ray_input(i,q,wrong and i==0)
 click("Potwierdź część");locate(c["name"]+" · osobna część")
def ray_input(i,q,wrong):
 assert i==0 and q["axis"]=="z" and q["direction"]==-1 and not q["clear"]
 coords("Początek pomiaru",q["origin_cm"]);pick("Kierunek sprawdzenia","Z−");pick("Warunek","Pierwsza powierzchnia");enter("Oczekiwana odległość (cm)",q["distance_cm"]+(3 if wrong else 0))
def saved_names():return sorted(adb("shell","find","/sdcard/Download","/sdcard/Documents","-name","Bob-inline-qa*.glb").decode().splitlines())
def ensure_no_artifact(old):assert saved_names()==old and not files() and all(not any(r.get(k) for k in ("archive","image","url","result_url")) for r in history())
def chat_draft(text):
 # Composer hint uniquely identifies an empty unsent field. Exact focused field is required, not just keyboard presence.
 n=locate("Napisz wiadomość","android.widget.EditText",scroll=False);tap(n);time.sleep(.4);adb("shell","input","text",text)
 hit=wait_for(lambda r:next((q for q in r.iter("node") if q.get("class")=="android.widget.EditText" and q.get("text")==text and q.get("focused")=="true"),None),timeout=10);assert hit is not None
 adb("shell","input","keyevent","4");time.sleep(.4);locate(text,"android.widget.EditText",scroll=False)
def clear_draft(text):
 n=locate(text,"android.widget.EditText",scroll=False);tap(n);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");time.sleep(.3);adb("shell","input","keyevent","4");locate("Napisz wiadomość","android.widget.EditText",scroll=False)
def no_model_button():assert_absent(PREVIEW,"Zapisz GLB…");assert not saved_names()
def open_form():
 click(BUTTON);reveal(FORM)
def prepare(wrong=False):
 for i,c in enumerate(PLAN["assembly"]):component(c,wrong and i==0)
 click("Dodaj styk");c=PLAN["contacts"][0];pick("Dolna część",c["lower"]);pick("Górna część",c["upper"])
 for i,q in enumerate(c["samples_cm"],1):coords("Punkt "+str(i),q)
 before=time.monotonic();click("Sprawdź zestaw części");reveal(REVIEW);capture("inline-review-wrong" if wrong else "inline-review");return before
def verified_preview():
 click("Uruchom lokalnie");wait_for(lambda r:find(r,PREVIEW,"android.widget.ImageView"),timeout=95);capture("inline-actual-preview")
def saf(cancel=False):
 click("Zapisz GLB…");f=wait_for(lambda r:next((q for q in r.iter("node") if "documentsui" in q.get("package","") and q.get("class")=="android.widget.EditText" and visible(q)),None),timeout=30)
 if cancel:
  adb("shell","input","keyevent","4");time.sleep(2);assert not saved_names();return
 name="Bob-inline-qa1.glb";tap(f);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",name)
 wait_for(lambda r:next((q for q in r.iter("node") if "documentsui" in q.get("package","") and q.get("class")=="android.widget.EditText" and q.get("text")==name),None),timeout=15)
 tap(wait_for(lambda r:next((q for q in r.iter("node") if "documentsui" in q.get("package","") and q.get("text","").upper() in ("SAVE","ZAPISZ") and q.get("enabled")=="true"),None),timeout=20));reveal(SAVED);capture("inline-saved")
 paths=saved_names();assert len(paths)==1 and paths[0].endswith("/"+name);raw=adb("exec-out","cat",paths[0]);assert sha(raw)==GOLD and raw[:4]==b"glTF"
 (OUT/"inline-saved.glb").write_bytes(raw);doc=json.loads(raw[20:20+struct.unpack_from("<I",raw,12)[0]]);assert [n["name"] for n in doc["nodes"]]==["base","upper"];(OUT/"inline-receipt.json").write_text(json.dumps({"bytes":len(raw),"sha256":sha(raw),"node_names":[n["name"] for n in doc["nodes"]],"readback_exact":True,"explicit_saf":True},sort_keys=True)+"\n");print("PASS real exact GLB",len(raw),sha(raw),flush=True)
def opt_in():
 p=prefs();flag=p.find("boolean[@name='local_geometry_pilot_opt_in070']");return flag is not None and flag.get("value")=="true"
def parse_geometry_logs(text):
 events=[]
 for line in text.splitlines():
  m=re.fullmatch(r"I/BobGeometry074\(\s*\d+\):\s+(G074_[0-9]+_[a-z0-9_-]{1,160})",line.strip())
  if not m:m=re.fullmatch(r"I/BobGeometry070\(\s*\d+\):\s+(HOST_[a-zA-Z0-9_]{1,110})",line.strip())
  if m:events.append(m.group(1))
 assert len(events)<=1500,"bounded stage trace exceeded"
 return events
def bounded_native_trace():
 # Always capture the two fixed diagnostic tags and crash flag before caller uninstalls or kills emulator.
 raw=adb("logcat","-d","-v","brief","-s","BobGeometry070","BobGeometry074","AndroidRuntime",timeout=30)
 text=raw.decode("utf-8","replace");events=parse_geometry_logs(text)
 (OUT/"inline074-stage-trace.json").write_text(json.dumps({"events":events,"raw_sha256":sha(raw),"raw_bytes":len(raw),"fatal_exception":"FATAL EXCEPTION" in text},indent=2)+"\n")
 return events
def negative_after_positive(gold,original,saved):
 # Strictly after real verified preview + exact saved GLB, never a blind second positive.
 click("Zamknij kartę modelu");open_form();before=prepare(True)
 assert (time.monotonic()-before)*1000 < 20000,"wrong-ray review too old; HOLD before compute"
 prior=bounded_native_trace()
 tap(locate("Uruchom lokalnie",scroll=False));time.sleep(.35);elapsed=round((time.monotonic()-before)*1000)
 (OUT/"inline074-negative-review-timing.json").write_text(json.dumps({"before_offer_to_after_run_ms_upper_bound":elapsed})+"\n");assert elapsed<25000
 wait_for(lambda r:next((q for q in r.iter("node") if q.get("text")=="Model niezatwierdzony lub nieaktualny. Niczego nie zapisano."),None),timeout=95);capture("inline074-negative-held")
 events=bounded_native_trace();assert events[:len(prior)]==prior,"stage trace lost pre-negative prefix";new=events[len(prior):]
 def suffix(code):return [e.split("_",2)[2].removeprefix(code+"_") for e in new if re.match(r"G074_[0-9]+_"+code+r"_",e)]
 assert suffix("pilot_part_source")==[gold["parts"][0]["source_sha"]+"_"+str(gold["parts"][0]["source_bytes"])]
 assert suffix("host_source_exact")==suffix("pilot_part_source") and suffix("host_admission")==["1"]
 assert suffix("pilot_contract_receipt")==[gold["parts"][0]["receipt_sha"]+"_"+str(gold["parts"][0]["receipt_bytes"])]
 assert (suffix("pilot_independent_verify")==["0"] or any("_pilot_independent_verify_exception" in e for e in new)) and "HOST_semantic_held" in new
 assert not any("_pilot_part_accepted" in e or "_pilot_assembly_state_verified" in e or "_pilot_inline_preview_shown_1" in e for e in new)
 assert_absent(PREVIEW,"Zapisz GLB…");assert saved_names()==saved and sha(adb("exec-out","cat",saved[0]))==gold["glb_sha"] and history()==original
 assert adb("exec-out","cat","/sdcard/Documents/BobQAOne/keep.txt")==b"synthetic BobQAOne\n"
 assert not files()
 (OUT/"inline074-negative-semantic-proof.json").write_text(json.dumps({"source_sha":gold["parts"][0]["source_sha"],"receipt_sha":gold["parts"][0]["receipt_sha"],"independent_rejected":True,"saved_original_unchanged":True,"stage_trace":new},indent=2)+"\n")
 print("PASS INLINE074 wrong-ray native independent receipt rejection after positive; original saved bytes unchanged",flush=True)
def positive_only():
 adb("shell","cmd","connectivity","airplane-mode","enable");adb("shell","svc","wifi","disable");adb("shell","svc","data","disable");assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1" and adb("shell","settings","get","global","wifi_on").strip()==b"0"
 adb("shell","wm","size","1080x2400");adb("shell","wm","density","240");adb("shell","am","start","-W","-n",activity);time.sleep(5);seed_profile();assert not opt_in() and not saved_names()
 # Real fresh scope, no old task or user history injected. One known positive plan only.
 n="BobQAOne";adb("shell","mkdir","-p","/sdcard/Documents/"+n);marker=OUT/(n+"-keep.txt");marker.write_bytes(b"synthetic BobQAOne\n");adb("push",str(marker),"/sdcard/Documents/"+n+"/keep.txt");select_project(n)
 send(GOAL,NOTICE,"inline074-goal",goal=GOAL,depth=0);send("dopracuj","Nadal chodzi o polecenie","inline074-continuation",goal=GOAL,depth=1);original=history()
 click(BUTTON);locate("Włącz lokalny warsztat 3D");assert not opt_in();click("Włącz lokalny warsztat 3D");reveal(FORM);assert opt_in()
 for c in PLAN["assembly"]:component(c)
 click("Dodaj styk");c=PLAN["contacts"][0];pick("Dolna część",c["lower"]);pick("Górna część",c["upper"])
 for i,q in enumerate(c["samples_cm"],1):coords("Punkt "+str(i),q)
 before=time.monotonic();click("Sprawdź zestaw części");reveal(REVIEW);capture("inline074-reviewed")
 # Conservative bound measured BEFORE starting the review, not after. No draft pause or negative scan.
 assert (time.monotonic()-before)*1000 < 20000,"review already too old; HOLD before compute"
 tap(locate("Uruchom lokalnie",scroll=False));time.sleep(.35);elapsed=round((time.monotonic()-before)*1000);(OUT/"inline074-review-timing.json").write_text(json.dumps({"before_offer_to_after_run_ms_upper_bound":elapsed})+"\n")
 assert elapsed<25000,"review start timing outside conservative bound"
 def terminal(r):
  image=find(r,PREVIEW,"android.widget.ImageView");held=next((x for x in r.iter("node") if x.get("text")=="Model niezatwierdzony lub nieaktualny. Niczego nie zapisano."),None)
  status=next((x for x in r.iter("node") if x.get("text")=="Model 3D zweryfikowany; możesz obejrzeć i zapisać."),None)
  return ("image",image) if image is not None else ("held",held) if held is not None else ("verified-status",status) if status is not None else None
 mode,_=wait_for(terminal,timeout=95)
 if mode=="held":capture("inline074-positive-held");raise AssertionError("positive reviewed model returned HOLD")
 locate(PREVIEW,"android.widget.ImageView");capture("inline074-positive-preview")
 # Actual native proof must agree with local independently validated source+receipt+GLB digests.
 events=bounded_native_trace();assert not json.loads((OUT/"inline074-stage-trace.json").read_text())["fatal_exception"];gold=json.loads((Path(__file__).parent/"expected-host-digests.json").read_text())
 def suffix(code):return [e.split("_",2)[2].removeprefix(code+"_") for e in events if re.match(r"G074_[0-9]+_"+code+r"_",e)]
 assert suffix("pilot_part_source")==[q["source_sha"]+"_"+str(q["source_bytes"]) for q in gold["parts"]]
 assert suffix("host_source_exact")==suffix("pilot_part_source")
 assert suffix("pilot_contract_receipt")==[q["receipt_sha"]+"_"+str(q["receipt_bytes"]) for q in gold["parts"]]
 assert suffix("pilot_independent_verify")==["1","1"] and suffix("host_admission")==["1","1"]
 assert suffix("pilot_preview_glb_exact")==[gold["glb_sha"]+"_"+str(gold["glb_bytes"])] and suffix("inline_png_dimensions")==["256_256_1"] and suffix("pilot_inline_preview_shown")==["1"]
 assert any("_pilot_assembly_state_verified" in e for e in events)
 saf();saved=saved_names();assert len(saved)==1 and history()==original and adb("exec-out","cat","/sdcard/Documents/"+n+"/keep.txt")==b"synthetic BobQAOne\n"
 print("PASS INLINE074 fresh positive diagnostic exact source, receipt, verified assembly, preview and explicit SAF bytes",flush=True)
 negative_after_positive(gold,original,saved)
 print("PASS INLINE074 positive then independent wrong-ray rejection; diagnostic only, not full draft/restart/scope native gate",flush=True)
if __name__=="__main__":
 assert os.getenv("BOB_INLINE074_REVIEWED_DIAGNOSTIC_GATE")=="1","HOLD before review/activation"
 try:positive_only()
 except BaseException:
  try:capture("inline074-first-failure")
  except Exception:pass
  try:bounded_native_trace()
  except Exception:print("HOLD actual diagnostic log unavailable",flush=True)
  raise
 else:bounded_native_trace()
 finally:(OUT/"inline074-input-trace.json").write_text(json.dumps(TRACE,separators=(",",":"),ensure_ascii=False)+"\n")
