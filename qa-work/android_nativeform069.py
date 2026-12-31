"""Actual generated form APK on disposable emulator: real UI persistence and SAF CSV."""
import os,sys,time,shlex,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,node,tap,wait_for,capture,OUT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from native_form_fixture069 import FIELDS,CSV
from native_form069 import package_for
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
pkg=package_for(FIELDS);apk=Path(os.environ["BOB_FORM_QA_APK"])
assert b"Success" in adb("install",str(apk),timeout=120)
def launch():adb("shell","am","start","-W","-n",pkg+"/pl.bob.form.FormActivity")
def exact(root,text,package=pkg):
 return next((n for n in root.iter("node") if n.get("package")==package and n.get("class")=="android.widget.Button" and n.get("text","").casefold()==text.casefold()),None)
def field(name):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.EditText" and n.get("content-desc")==name),None))
def fill(name,value):
 e=field(name);tap(e)
 adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(value.replace(" ","%s")))
 wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.EditText" and n.get("content-desc")==name and n.get("text")==value),None))
def button(name):
 adb("shell","input","keyevent","4");time.sleep(.4);tap(wait_for(lambda r:exact(r,name)))
def seen(text):
 return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and text in n.get("text","")),None))
launch()
for k,v in zip(("Nazwa","Ilosc","Data wpisu"),("=2+2","-2.5","2026-02-31")):fill(k,v)
button("Dodaj wpis");seen("Wybierz prawidłową datę");seen("Liczba zapisanych wpisów: 0");capture("invalid-date")
fill("Data wpisu","2026-12-30");button("Dodaj wpis");seen("Liczba zapisanych wpisów: 1");seen("=2+2");capture("first-record")
for k,v in zip(("Nazwa","Ilosc","Data wpisu"),("Kot","7","2026-12-31")):fill(k,v)
button("Dodaj wpis");seen("Liczba zapisanych wpisów: 2");capture("second-record")
adb("shell","am","force-stop",pkg);launch();seen("Liczba zapisanych wpisów: 2");seen("Kot");seen("=2+2");capture("restored-records")
tap(wait_for(lambda r:exact(r,"Eksportuj CSV")))
def roots(r):
 return next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("content-desc") in ("Show roots","Open navigation drawer")),None)
tap(wait_for(roots))
tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("text")=="Downloads"),None)))
tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("text","").upper()=="SAVE" and n.get("enabled")=="true"),None)))
seen("CSV zapisany w wybranym miejscu.");capture("export-complete")
actual=adb("exec-out","cat","/sdcard/Download/formularz.csv")
assert actual==CSV,(actual,CSV);(OUT/"exported.csv").write_bytes(actual)
adb("shell","am","force-stop",pkg);launch();seen("Liczba zapisanych wpisów: 2")
proof=adb("shell","dumpsys","package",pkg).decode()
assert "android.permission.INTERNET" not in proof and "android.permission.WRITE_EXTERNAL_STORAGE" not in proof
(OUT/"native-form-apk-sha.txt").write_text(hashlib.sha256(apk.read_bytes()).hexdigest())
print("PASS actual Android native form invalid date held, two local records restored after process restart, exact SAF CSV formula neutralization, no network/storage permissions",flush=True)
