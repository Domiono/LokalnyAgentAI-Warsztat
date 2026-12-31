"""Actual disposable Android chat + local SAF; XLSX XML/cells and hashes."""
import os,time,sys,json,re,xml.etree.ElementTree as ET,unicodedata,shlex,hashlib
from pathlib import Path
from android_controls import adb,capture,last_turn,dump,node,tap,wait_for,OUT
from android_input065 import send_exact
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1"
assert adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from table_xlsx_fixture069 import *
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def history():
 raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def ascii_text(q):
 return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def send(q,e,label):
 typed=ascii_text(q);send_exact(typed);last_turn(e,submitted=typed);capture(label);return history()[-1]
def reveal_button():
 for attempt in range(12):
  root=ET.fromstring(dump())
  found=next((x for x in reversed(list(root.iter("node"))) if x.get("text")=="Zapisz arkusz Excel (XLSX)"),None)
  if found is not None:return found
  sv=next(n for n in root.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-40 if attempt<6 else b+40),str(x),str(b+40 if attempt<6 else d-40),"450");time.sleep(1)
 capture("tablexlsx069-button-missing");raise RuntimeError("No current workbook button")
def paths():
 return set(adb("shell","find /sdcard/Download /sdcard/Documents -name 'Bob-tablexlsx069-*.xlsx' 2>/dev/null || true").decode().splitlines())
def save(row,body,totals,label):
 before=paths();prefix="Bob-tablexlsx069-"+label;tap(reveal_button())
 field=lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None)
 filename=wait_for(field,timeout=30);name=prefix+".xlsx" if filename.get("text","").endswith(".xlsx") else prefix
 tap(filename);adb("shell","input","keycombination","113","29");adb("shell","input","text",shlex.quote(name))
 wait_for(lambda root:field(root) if field(root) is not None and field(root).get("text","")==name else None,timeout=15)
 save_node=wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("text","").upper() in ("SAVE","ZAPISZ") and n.get("enabled")=="true"),None),timeout=30)
 capture(prefix+"-picker");tap(save_node)
 wait_for(lambda root:next((n for n in root.iter("node") if "Arkusz XLSX zapisany i potwierdzony bajtowo." in n.get("text","")),None),timeout=40)
 capture(prefix+"-saved")
 added=paths()-before;assert len(added)==1,added
 path=next(iter(added));target=OUT/(prefix+".xlsx");adb("pull",path,str(target));raw=target.read_bytes()
 assert check(raw,body,totals)==row["anchor"]["table_xlsx069"]["sha"]
 assert "table_xlsx069" not in history()[-1]["anchor"] and history()[-1]["anchor"]["digest065"]==row["anchor"]["digest065"]
 return path,raw
send(IMPORT,"2 pełnych rekordów","tablexlsx069-import")
held=send(MIXED,"Nie potwierdziłem jednej wklejonej tabeli","tablexlsx069-mixed");assert "table_xlsx069" not in held.get("anchor",{})
first=send(TOTAL,"dodatkowy wiersz dokładnych sum","tablexlsx069-totals")
p1,b1=save(first,TABLE,True,"totals")
send(SUMMARY,"Suma: 8,25","tablexlsx069-summary")
second=send(PLAIN,"Bez dodatkowych obliczeń","tablexlsx069-plain")
p2,b2=save(second,TABLE,False,"plain");assert p1!=p2
send(IMPORT_PRECISE,"2 pełnych rekordów","tablexlsx069-precision-import")
third=send(TOTAL,"2 wartości o ponad 15 cyfrach","tablexlsx069-precision")
p3,b3=save(third,PRECISION,True,"precision");assert p3 not in (p1,p2)
adb("pull",p1,str(OUT/"tablexlsx069-totals-rechecked.xlsx"));assert (OUT/"tablexlsx069-totals-rechecked.xlsx").read_bytes()==b1
send(PLAIN,"Bez dodatkowych obliczeń","tablexlsx069-cancel-start");before=paths();tap(reveal_button())
wait_for(lambda root:next((n for n in root.iter("node") if n.get("package","").endswith("documentsui") and n.get("class")=="android.widget.EditText"),None),timeout=30)
for attempt in range(3):
 root=ET.fromstring(dump())
 if not any(n.get("package","").endswith("documentsui") for n in root.iter("node")):break
 adb("shell","input","keyevent","4");time.sleep(1)
wait_for(lambda root:next((n for n in root.iter("node") if "Anulowano zapis arkusza" in n.get("text","")),None),timeout=30);assert paths()==before
send(IMPORT_AGG,"2 pełnych rekordów","tablexlsx069-aggregate")
held=send(TOTAL,"Tabela zawiera już wiersz","tablexlsx069-aggregate-hold");assert "table_xlsx069" not in held.get("anchor",{})
print("PASS Android actual XLSX SAF, exact XML/cells and own SHA, precision text, totals, old preserved, cancel",flush=True)
