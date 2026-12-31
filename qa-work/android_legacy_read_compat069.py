"""Actual final APK UI: restored legacy dispatch, guarded mixed reads, routine replay.
Only disposable synthetic emulator, no product hooks or model/network injection.
"""
import json,os,re,sys,time,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,last_turn,node,tap,wait_for,verify_project,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import readonly_batch_fixture065 as batch
import natural_read_plan_fixture066 as ordered
import polite_read_fixture066 as polite
import project_routines_fixture065 as routine
import learn_routine_fixture067 as learned
from polite_read066 import HOLD
base="/sdcard/Documents/BobQA/"
# Case-insensitive Android external storage can otherwise conflate Dane.csv
# and dane.csv. Keep both synthetic inputs independently addressable.
renames={n:"batch"+n for n in batch.FILES}
def batch_cmd(q):
    for old,new in renames.items():q=q.replace(old,new)
    return q
files={renames[n]:v for n,v in batch.FILES.items()}
files.update({"Dane.csv":routine.CSV,"Config.json":routine.JSON,"Miasto.glb":ordered.FILES["Miasto.glb"],"Obraz.png":ordered.FILES["Obraz.png"],"Price.py":polite.FILES["Price.py"]})
adb("shell","mkdir","-p",base)
def put(name,data):
    f=OUT/("source-"+name);f.write_bytes(data);adb("push",str(f),base+name);files[name]=data
for n,b in list(files.items()):put(n,b)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
for _ in range(4):
    if any("documentsui" in n.get("package","") for n in ET.fromstring(dump()).iter("node")):break
    tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
verify_project()
def fold(q):
    return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def prefs():
    return ET.fromstring(adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml"))
def latest():
    return json.loads(prefs().find("string[@name='chat_history']").text)[-1]
def reveal(fragment):
    for i in range(12):
        root=ET.fromstring(dump())
        if any(fragment in n.get("text","") for n in root.iter("node")):return
        scroll=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
        a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
        adb("shell","input","swipe",str(x),str(d-35 if i<6 else b+35),str(x),str(b+35 if i<6 else d-35),"450");time.sleep(.7)
    capture("missing-actual-answer")
    raise AssertionError("Expected latest response not revealed")
def send(q,fragment,label,submitted=None,exact=False):
    typed=fold(q);assert typed.isascii()
    send_exact(typed)
    last_turn(fragment,submitted=typed if submitted is None else submitted,exact=exact)
    row=latest();reveal(fragment);capture(label)
    print("PASS "+label,flush=True)
    return row
def unchanged():
    for name,value in files.items():
        path=OUT/("check-"+name);adb("pull",base+name,str(path));assert path.read_bytes()==value,name
    assert b"output.txt" not in adb("shell","ls",base)
# Original complete explicit batch results, including exact cryptographic
# evidence, no generic paired fallback. Existing fixture checks all outputs.
row=send(batch_cmd(batch.Q),"Wyniki planu lokalnych odczytów","legacy-batch")
batch.check(row["content"]);assert row["anchor"]["kind"]=="project_read"
row=send(batch_cmd(batch.BAD),"krok 2 nie jest obsługiwanym lokalnym odczytem","legacy-batch-held")
assert "Suma: 30" not in row["content"]
row=send(batch.FOLLOW,"300 l/h = 5 l/min.","legacy-batch-follow")
assert "180 l/h = 3 l/min." in row["content"]
send("A dla 600","600 l/h = 10 l/min.","legacy-follow")
# Holds must not silently perform the read or any requested modification.
for i,(q,expected) in enumerate(ordered.MIXED[:2]):
    row=send(q,expected,"ordered-held-"+str(i))
    assert "Powtórzone klucze w tych samych obiektach JSON" not in row["content"]
for i,q in enumerate(polite.MIXED[:2]):
    send(q,HOLD,"polite-held-"+str(i),exact=True)
unchanged()
# Explicit and learned routines own the safe legacy grammar, not the
# generic paired-goal parser. Check validation, persistence and fresh values.
generic="Zapisz lokalną rutynę projektu"
send(routine.INVALID,"Nie zapisałem ani nie wykonałem rutyny","routine-invalid",generic)
send(routine.SAVE,"Zapisałem rutynę Przeglad","routine-save",generic)
row=send(routine.RUN,"Suma: 12","routine-run")
assert "JSON: 1." in row["content"]
row=send(learned.PLAN,"Suma: 12","learn-plan-first")
assert row["anchor"]["kind"]=="project_read" and row["anchor"].get("learn_routine067")
put("Dane.csv",routine.CSV_CHANGED)
send(learned.LEARN_PLAN,"Nie zapamiętałem planu","learn-stale-hold")
put("Dane.csv",routine.CSV)
send(learned.PLAN,"Suma: 12","learn-plan-current")
send(learned.LEARN_PLAN,"Zapamiętałem sprawdzony plan jako rutynę Kontrola","learn-saved")
unchanged()
put("Dane.csv",routine.CSV_CHANGED);put("Config.json",routine.JSON_CHANGED)
adb("shell","am","force-stop","pl.localagent.ai.bob")
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
verify_project()
for q,label in ((routine.RUN,"routine-fresh"),(learned.RUN_PLAN,"learn-fresh")):
    row=send(q,"Suma: 20",label);assert "JSON: 0." in row["content"]
unchanged()
print("PASS actual Android legacy batch, guarded mixed/ambiguous/polite, explicit and learned routines across process restart; exact source bytes",flush=True)
