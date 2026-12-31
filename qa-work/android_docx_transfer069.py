"""Actual Android source-ready transfer guidance and safe workshop HOLD."""
import os,time,sys,json,hashlib,shlex,re,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from docx_transfer_fixture069 import TRANSFER,REMOTE,APPROVE,STATUS
from docx_source069 import SOURCE,SOURCE_SHA
pkg="pl.localagent.ai.bob";target="BobQA069-docx-transfer.zip"
def paths():return [x for x in adb("shell","find","/sdcard/Download","/sdcard/Documents","-name",target).decode().splitlines() if x.startswith("/sdcard/")]
def ascii_text(q):return "".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c))
def history():
 raw=adb("exec-out","run-as",pkg,"cat","shared_prefs/private_agent.xml")
 return json.loads(ET.fromstring(raw).find("string[@name='chat_history']").text)
def reveal(text):
 for _ in range(12):
  r=ET.fromstring(dump());hits=[n for n in r.iter("node") if text in n.get("text","")]
  if hits:return hits[-1]
  sv=next(n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(b+40),str(x),str(d-40),"450");time.sleep(1)
 capture("docxtransfer069-unrevealed");raise RuntimeError("Missing chat result")
def send(q,e,label):
 typed=ascii_text(q);send_exact(typed);reveal(e);last_turn(e,submitted=typed);capture("docxtransfer069-"+label)
 row=history()[-1];a=row["anchor"]
 assert a=={"kind":"docx_program069","archive_sha":SOURCE_SHA,"source_sha":SOURCE_SHA,"build_state":"source_ready"},row
 assert row.get("archive")==SOURCE_SHA+".zip" and not row.get("image"),row
 assert adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+row["archive"])==SOURCE
 return row
def button_latest():
 for _ in range(12):
  r=ET.fromstring(dump());hits=[n for n in r.iter("node") if n.get("text")=="Zapisz źródła programu (ZIP)"]
  if hits:return hits[-1]
  sv=next(n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-35),str(x),str(b+35),"450");time.sleep(1)
 raise AssertionError("Missing actual source ZIP save UI")
air=adb("shell","settings","get","global","airplane_mode_on").strip();wifi=adb("shell","settings","get","global","wifi_on").strip();mobile=adb("shell","settings","get","global","mobile_data").strip()
try:
 adb("shell","cmd","connectivity","airplane-mode","enable");adb("shell","svc","wifi","disable");adb("shell","svc","data","disable")
 assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
 adb("shell","mkdir","-p","/sdcard/Documents","/sdcard/Download")
 for path in paths():adb("shell","rm","-f",path)
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 send("a możesz mi zrobić program do odczytu plików docx na Androidzie?","Przygotowałem źródła prostego czytnika DOCX","source")
 send(TRANSFER,"Wczytaj ZIP czytnika DOCX z telefonu","transfer")
 tap(button_latest())
 def picker_field(root):
  return next((n for n in root.iter("node") if "documentsui" in n.get("package","") and n.get("class")=="android.widget.EditText" and n.get("enabled")=="true"),None)
 edit=wait_for(picker_field);name=target if edit.get("text","").endswith(".zip") else target[:-4]
 tap(edit);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(name))
 wait_for(lambda r:picker_field(r) if picker_field(r) is not None and picker_field(r).get("text")==name else None)
 save=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("enabled")=="true" and n.get("text","").upper() in ("SAVE","ZAPISZ")),None))
 capture("docxtransfer069-picker");tap(save);node("Źródła ZIP zapisane i potwierdzone.")
 found=paths();assert len(found)==1,found;out=adb("exec-out","cat",found[0]);assert out==SOURCE and hashlib.sha256(out).hexdigest()==SOURCE_SHA
 (OUT/"docxtransfer069-android-source.zip").write_bytes(out);capture("docxtransfer069-saved")
 send(REMOTE,"Nie mam potwierdzonego dostępu do dedykowanego publicznego warsztatu","remote-hold")
 send(APPROVE,"Nie uruchamiam obcego workflow","approval-hold")
 send(STATUS,"Nie ma potwierdzonego zlecenia kompilacji","status")
 assert adb("shell","pm","list","packages","pl.bob.docxviewer").strip()==b""
 print("PASS Android offline transfer advice, actual local ZIP export exact bytes for PC, no dispatch or fake run.")
finally:
 adb("shell","cmd","connectivity","airplane-mode","enable" if air==b"1" else "disable")
 adb("shell","svc","wifi","enable" if wifi==b"1" else "disable")
 adb("shell","svc","data","enable" if mobile==b"1" else "disable")
