"""Actual offline Android chat creates distinct native composed source archives."""
import os,time,sys,json,hashlib,shlex,re,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
import native_composed_form069 as app
from native_compose_intent_fixture069 import ASK,FIELDS,FORMULA,DIRECT,A,B
pkg="pl.localagent.ai.bob";target="BobQA069-compose-source.zip"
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
  top,bottom=b+40,d-40
  start,end=(bottom,top) if _<6 else (top,bottom)
  adb("shell","input","swipe",str(x),str(start),str(x),str(end),"450");time.sleep(1)
 capture("nativecomposeintent069-unrevealed");raise RuntimeError("Missing chat result")
def send(q,e,label,fields=None):
 typed=ascii_text(q);send_exact(typed);last_turn(e,submitted=typed);reveal(e);capture("nativecomposeintent069-"+label)
 row=history()[-1]
 if fields is None:assert "archive" not in row,row;return None
 a=row["anchor"];assert a["kind"]=="native_composed_form069" and a["build_state"]=="source_ready" and not row.get("image"),row
 name=row["archive"];raw=adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)
 assert name==hashlib.sha256(raw).hexdigest()+".zip" and app.valid_archive(raw,a) and app.source_spec(raw)==fields,row
 (OUT/("nativecomposeintent069-"+label+".zip")).write_bytes(raw)
 return raw
def button_latest():
 for _ in range(12):
  r=ET.fromstring(dump());hits=[n for n in r.iter("node") if n.get("text")=="Zapisz źródła formularza z obliczeniami (ZIP)"]
  if hits:return hits[-1]
  sv=next(n for n in r.iter("node") if n.get("class")=="android.widget.ScrollView")
  a,b,c,d=map(int,re.findall(r"\d+",sv.get("bounds","")));x=(a+c)//2
  adb("shell","input","swipe",str(x),str(d-35),str(x),str(b+35),"450");time.sleep(1)
 raise AssertionError("Missing actual composed ZIP save UI")
air=adb("shell","settings","get","global","airplane_mode_on").strip();wifi=adb("shell","settings","get","global","wifi_on").strip();mobile=adb("shell","settings","get","global","mobile_data").strip()
try:
 adb("shell","cmd","connectivity","airplane-mode","enable");adb("shell","svc","wifi","disable");adb("shell","svc","data","disable")
 assert adb("shell","settings","get","global","airplane_mode_on").strip()==b"1"
 adb("shell","mkdir","-p","/sdcard/Documents","/sdcard/Download")
 for path in paths():adb("shell","rm","-f",path)
 adb("shell","am","start","-W","-n",pkg+"/pl.localagent.ai.MainActivity");time.sleep(8)
 send(ASK,"Jakie pola ma mieć","ask")
 send(FIELDS,"Jak ma się nazywać wynik","fields")
 first=send(FORMULA,"Obliczany wynik: Kwota = stawka razy dni","schemaA",A)
 assert send("ale możesz przygotować apk?","nie powstał APK","capability",A)==first
 assert send("Przygotuj APK","nie powstał APK","build-unavailable",A)==first
 second=send(DIRECT,"Obliczany wynik: Cena = suma przez liczba_sztuk","schemaB",B);assert first!=second and app.package_for(A)!=app.package_for(B)
 tap(button_latest())
 def picker_field(root):
  return next((n for n in root.iter("node") if "documentsui" in n.get("package","") and n.get("class")=="android.widget.EditText" and n.get("enabled")=="true"),None)
 edit=wait_for(picker_field);name=target if edit.get("text","").endswith(".zip") else target[:-4]
 tap(edit);adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(name))
 wait_for(lambda r:picker_field(r) if picker_field(r) is not None and picker_field(r).get("text")==name else None)
 save=wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("enabled")=="true" and n.get("text","").upper() in ("SAVE","ZAPISZ")),None))
 capture("nativecomposeintent069-picker");tap(save);node("Źródła ZIP zapisane i potwierdzone.")
 found=paths();assert len(found)==1,found;out=adb("exec-out","cat",found[0]);assert out==second and app.source_spec(out)==B
 (OUT/"nativecomposeintent069-composeB-saved.zip").write_bytes(out);capture("nativecomposeintent069-saved")
 send("Przetestuj ten program","nie jest test uruchomienia","test",B)
 send("zainstaluj tę aplikację","Nie instaluję jej automatycznie","install",B)
 send("Zrób formularz z obliczeniami na Androida: Nazwa, Stawka tekst, Dni; Kwota = stawka razy dni","Nie potwierdziłem powiązania wzoru","bind-hold")
 send("Przygotuj APK","Nie potwierdziłem powiązania wzoru","bind-build-hold")
 corrected=send("Pola: Nazwa, Stawka liczba, Dni liczba","Obliczany wynik: Kwota = stawka razy dni","binding-correction",A)
 # This exact sensitive synthetic request is intentionally redacted in the journal.
 q=ascii_text("Zrób formularz z obliczeniami na Androida: Nazwa, PESEL; Kwota = stawka razy dni")
 before=adb("shell","run-as",pkg,"ls","files/chat-previews").splitlines()
 send_exact(q)
 e="Nie potwierdziłem bezpiecznego formularza z obliczeniami."
 last_turn(e,submitted="[Pominięto prywatny zakres aplikacji]")
 rows=history();assert all(q not in str(r) for r in rows),rows
 row=rows[-1];assert "archive" not in row and not row.get("image") and row["anchor"]=={"kind":"native_compose_plan069","mode":"create","fields":None,"implicit":[],"result":None,"formula":None,"info":False},row
 assert adb("shell","run-as",pkg,"ls","files/chat-previews").splitlines()==before
 reveal(e);capture("nativecomposeintent069-hold")
 send("Przygotuj APK","Jakie pola ma mieć","hold-build")
 assert adb("shell","run-as",pkg,"ls","files/chat-previews").splitlines()==before
 for raw in (first,second,corrected):
  name=hashlib.sha256(raw).hexdigest()+".zip"
  assert adb("exec-out","run-as",pkg,"cat","files/chat-previews/"+name)==raw
 assert adb("shell","pm","list","packages","pl.bob.ledger").strip()==b""
 print("PASS Android offline natural schema clarification and two exact composed source packages; actual local ZIP picker save; no local APK claim or install.")
finally:
 adb("shell","cmd","connectivity","airplane-mode","enable" if air==b"1" else "disable")
 adb("shell","svc","wifi","enable" if wifi==b"1" else "disable")
 adb("shell","svc","data","enable" if mobile==b"1" else "disable")
