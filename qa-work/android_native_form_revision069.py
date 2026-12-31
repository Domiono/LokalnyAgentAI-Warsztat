"""Actual offline Android chat: edit exact form schema into separate source copies."""
import os,time,sys,json,hashlib,shlex,re,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import native_form069 as app
from native_form_intent_fixture069 import A,ASK,FIELDS
from native_form_revision_fixture069 import ADD,ADDED,RENAME,RENAMED,REMOVE,REMOVED,TYPE,TYPED
pkg="pl.localagent.ai.bob";target="BobQA069-form-revision.zip";saved=[]
def paths():return [x for x in adb("shell","find","/sdcard/Download","/sdcard/Documents","-name",target).decode().splitlines() if x.startswith("/sdcard/")]
def ascii_text(q):return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def history():
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml");return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def reveal(text):
 for _ in range(12):
  r=ET.fromstring(dump());hits=[n for n in r.iter("node") if text in n.get("text","")]
  if hits:return hits[-1]
  sv=next(n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+40),str(x),str(d-40),"450");time.sleep(1)
 capture("nativeformrevision069-unrevealed");raise RuntimeError("Missing chat result")
def send(q,e,label,fields=None):
 typed=ascii_text(q);send_exact(typed);reveal(e);last_turn(e,submitted=typed);capture("nativeformrevision069-"+label)
 row=history()[-1]
 if fields is None:assert "archive" not in row,row;return None
 a=row["anchor"];assert a["kind"]=="native_form069" and a["build_state"]=="source_ready" and not row.get("image"),row
 name=row["archive"];raw=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert name==hashlib.sha256(raw).hexdigest()+".zip" and app.valid_archive(raw,a) and app.source_fields(raw)==fields,row
 (OUT/("nativeformrevision069-"+label+".zip")).write_bytes(raw)
 saved.append((name,raw));return raw
def button_latest():
 for _ in range(12):
  r=ET.fromstring(dump());hits=[n for n in r.iter("node") if n.get("text")=="Zapisz źródła formularza (ZIP)"]
  if hits:return hits[-1]
  sv=next(n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-35),str(x),str(b+35),"450");time.sleep(1)
 raise AssertionError("Missing actual form ZIP save UI")
air=adb("shell","settings","get","global","airplane_mode_on").strip();wifi=adb("shell","settings","get","global","wifi_on").strip();mobile=adb("shell","settings","get","global","mobile_data").strip()
try:
 adb("shell","cmd","connectivity","airplane-mode","enable");adb("shell","svc","wifi","disable");adb("shell","svc","data","disable")
 assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
 adb("shell","mkdir","-p","/sdcard/Documents","/sdcard/Download")
 for path in paths():adb("shell","rm","-f",path)
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 send(ASK,"Jakie pola ma mieć","ask")
 old=send(FIELDS,"Kwota (liczba)","original",A)
 for q,fields,n in ((ADD,ADDED,"added"),(RENAME,RENAMED,"renamed"),(REMOVE,REMOVED,"removed"),(TYPE,TYPED,"typed")):
  prior=saved[-1][1];raw=send(q,"Przygotowałem nową wersję źródeł",n,fields);assert raw!=prior
  assert "Nie przenosi automatycznie zapisanych wpisów" in history()[-1]["content"]
 assert send("Dodaj pole Koszt i zbuduj APK","Nie potwierdziłem jednej dokładnej zmiany","hold",TYPED)==raw
 tap(button_latest())
 def picker_field(root):
  return next((n for n in root.iter("node") if "documentsui" in n.get("package","") and n.get("class")=="android.widget.EditText" and n.get("enabled")=="true"),None)
 edit=wait_for(picker_field);name=target if edit.get("text","").endswith(".zip") else target[:-4]
 tap(edit);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(name))
 wait_for(lambda r:picker_field(r) if picker_field(r) is not None and picker_field(r).get("text")==name else None)
 save=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("enabled")=="true" and n.get("text","").upper() in ("SAVE","ZAPISZ")),None))
 capture("nativeformrevision069-picker");tap(save);node("Źródła ZIP zapisane i potwierdzone.")
 found=paths();assert len(found)==1,found;out=adb("exec-out","cat",found[0]);assert out==raw and app.source_fields(out)==TYPED
 (OUT/"nativeformrevision069-final-saved.zip").write_bytes(out)
 for name,b in saved:assert adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)==b
 assert len({name for name,_ in saved})==5
 assert adb("shell","pm","list","packages","pl.bob.form").strip()==b""
 capture("nativeformrevision069-saved")
 print("PASS Android offline four exact independent form revisions; original five source artifacts retained, actual final ZIP picker save; no build/install.")
finally:
 adb("shell","cmd","connectivity","airplane-mode","enable" if air==b"1" else "disable")
 adb("shell","svc","wifi","enable" if wifi==b"1" else "disable")
 adb("shell","svc","data","enable" if mobile==b"1" else "disable")
