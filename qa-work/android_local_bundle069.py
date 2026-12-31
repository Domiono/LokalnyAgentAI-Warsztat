import os,time,sys,json,re,xml.etree.ElementTree as ET,unicodedata,shlex
from pathlib import Path
from android_controls import adb,capture,last_turn,dump,node,tap,wait_for,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1";assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from local_bundle_fixture069 import *
from pack_fixture057 import FILES as PBR_MAPS
from png_alpha056 import decode as decode_png
FILES={**FILES,**PBR_MAPS}
adb("shell","mkdir","-p","/sdcard/Documents/BobQA")
for n,v in FILES.items():
 f=OUT/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v)
 adb("shell","mkdir","-p","/sdcard/Documents/BobQA/"+str(Path(n).parent));adb("push",str(f),"/sdcard/Documents/BobQA/"+n)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
for attempt in range(4):
 root=ET.fromstring(dump())
 if any("documentsui" in n.get("package","") for n in root.iter("node")):break
 tap(node("Projekt:"));time.sleep(4)
tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)));node("Projekt: BobQA")
def history():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def ascii_text(q):return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def send(q,e,label):
 typed=ascii_text(q);send_exact(typed);last_turn(e,submitted=typed);capture(label);return history()[-1]
def reveal_button():
 for attempt in range(12):
  root=ET.fromstring(dump());found=next((x for x in reversed(list(root.iter("node"))) if x.get("text")=="Zapisz lokalną kopię (ZIP)"),None)
  if found is not None:return found
  sv=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-40 if attempt<6 else b+40),str(x),str(b+40 if attempt<6 else d-40),"450");time.sleep(1)
 raise RuntimeError("No current ZIP button")
def paths():return set(adb("shell","find /sdcard/Download /sdcard/Documents -name 'Bob-localbundle069-*.zip' 2>/dev/null || true").decode().splitlines())
def save(row,entries,files,label):
 before=paths();prefix="Bob-localbundle069-"+label;tap(reveal_button())
 field=lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None)
 filename=wait_for(field,timeout=30);name=prefix+".zip" if filename.get("text","").endswith(".zip") else prefix
 tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",shlex.quote(name))
 wait_for(lambda root:field(root) if field(root) is not None and field(root).get("text","")==name else None,timeout=15)
 save_node=wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30)
 tap(save_node);wait_for(lambda root:next((n for n in root.iter("node") if "Kopia ZIP zapisana i potwierdzona bajtowo." in n.get("text","")),None),timeout=40)
 capture(prefix+"-saved");added=paths()-before;assert len(added)==1,added
 path=next(iter(added));target=OUT/(prefix+".zip");adb("pull",path,str(target));raw=target.read_bytes()
 check(raw,row["anchor"],entries,files);return path,raw
pbr="Spakuj mapy PBR AO ao.png roughness rough.png metallic metal.png"
orm=send(pbr,"R = AO, G = roughness, B = metallic","bundle069-existing-pbr")
assert orm["anchor"]["kind"]=="resized_png"
image=orm.get("image","");assert re.fullmatch(r"[a-zA-Z0-9._-]+",image),orm
png=adb("exec-out","run-as","pl.localagent.ai.bob","cat","files/chat-previews/"+image)
rgb=decode_png(png);assert rgb[:3]==(8,8,3)
assert rgb[3]==bytes(c for y in range(8) for x in range(8) for c in (20+x,90+y,(x*17+y*3)%256))
for tail in (" i wyslij"," i usun ao.png"," do ZIP"):
 held=send(pbr+tail,"Nie potwierdziłem dokładnego lokalnego zakresu","bundle069-pbr-held-"+str(len(tail)))
 assert not held.get("image") and not held.get("archive"),held
mapzip=send("Spakuj ao.png i rough.png i metal.png do ZIP","Przygotowałem lokalną kopię ZIP: 3 plików","bundle069-maps-zip")
save(mapzip,["ao.png","rough.png","metal.png"],FILES,"pbr-maps")
send(PRE,"2/2 ma odczyt","bundle069-pre");held=send(MIXED,"Nie potwierdziłem dokładnego lokalnego zakresu","bundle069-hold");assert not held.get("archive")
f=OUT/"mutated-Config.json";f.write_bytes(MUTATION);adb("push",str(f),"/sdcard/Documents/BobQA/Config.json");files={**FILES,"Config.json":MUTATION}
a=send(PACK,"Przygotowałem lokalną kopię ZIP: 2 plików","bundle069-first");p1,b1=save(a,["Dane.csv","Config.json"],files,"first")
b=send(EXPLICIT,"Przygotowałem lokalną kopię ZIP: 2 plików","bundle069-second");p2,b2=save(b,["Obraz.png","folder/Notatka ze spacja.txt"],files,"second");assert p1!=p2
adb("pull",p1,str(OUT/"bundle069-first-rechecked.zip"));assert (OUT/"bundle069-first-rechecked.zip").read_bytes()==b1
send(EXPLICIT,"Przygotowałem lokalną kopię ZIP: 2 plików","bundle069-cancel");before=paths();tap(reveal_button())
wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None),timeout=30)
for attempt in range(3):
 root=ET.fromstring(dump())
 if not any(n.get("package","").endswith("documentsui") for n in root.iter("node")):break
 adb("shell","input","keyevent","4");time.sleep(1)
wait_for(lambda root:next((n for n in root.iter("node") if "Anulowano zapis kopii ZIP" in n.get("text","")),None),timeout=30);assert paths()==before
for n,v in files.items():
 target=OUT/("source-check-"+Path(n).name);adb("pull","/sdcard/Documents/BobQA/"+n,str(target));assert target.read_bytes()==v
print("PASS Android actual source ZIP snapshots, exact byte hashes, old copy and originals retained, cancel",flush=True)
