"""Actual generated composed record APKs: legitimate runtime, persistence, CSV through SAF."""
import os,sys,time,shlex,hashlib
from pathlib import Path
from android_controls import adb,tap,wait_for,capture,OUT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from native_composed_form_fixture069 import SPECS,CSV
from native_composed_form069 import package_for
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
target=Path(os.environ["BOB_COMPOSE_QA_DIR"])
for i,spec in enumerate(SPECS,1):
 pkg=package_for(spec);apk=target/f"ledger-{i}.apk"
 assert b"Success" in adb("install",str(apk),timeout=120)
 def launch():adb("shell","am","start","-W","-n",pkg+"/pl.bob.ledger.LedgerActivity")
 def button(name):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.Button" and n.get("text","").casefold()==name.casefold()),None))
 def field(name):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.EditText" and n.get("content-desc")==name),None))
 def fill(name,value):
  tap(field(name));adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(value.replace(" ","%s")))
  wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.EditText" and n.get("content-desc")==name and n.get("text")==value),None))
 def seen(text):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and text in n.get("text","")),None))
 def add(values):
  for f,v in zip(spec["fields"],values):fill(f["label"],v)
  adb("shell","input","keyevent","4");time.sleep(.4);tap(button("Dodaj wpis"))
 launch();seen(spec["result"]+" = "+spec["calc"]["formula"]+" (wynik automatyczny)")
 if i==1:
  add(["=2+2","12.5","3"]);seen("Kwota: 37.5");seen("Liczba zapisanych wpisów: 1");capture("ledger-first")
  add(["Kot","7","2"]);seen("Kwota: 14");seen("Liczba zapisanych wpisów: 2")
  adb("shell","am","force-stop",pkg);launch();seen("Liczba zapisanych wpisów: 2");seen("Kwota: 37.5");seen("Kwota: 14");capture("ledger-restored")
  tap(button("Eksportuj CSV"))
  tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("content-desc") in ("Show roots","Open navigation drawer")),None)))
  tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("text")=="Downloads"),None)))
  tap(wait_for(lambda r:next((n for n in r.iter("node") if "documentsui" in n.get("package","") and n.get("text","").upper()=="SAVE" and n.get("enabled")=="true"),None)))
  seen("CSV zapisany w wybranym miejscu.");capture("ledger-export")
  actual=adb("exec-out","cat","/sdcard/Download/obliczone-wpisy.csv")
  assert actual==CSV,(actual,CSV);(OUT/"composed-exported.csv").write_bytes(actual)
 else:
  add(["X","0","1"]);seen("Nie można dzielić przez zero.");seen("Liczba zapisanych wpisów: 0");capture("ledger-zero-held")
  add(["X","3","1"]);seen("Cena: 0.333333");seen("Liczba zapisanych wpisów: 1")
  adb("shell","am","force-stop",pkg);launch();seen("Liczba zapisanych wpisów: 1");seen("Cena: 0.333333");capture("ledger-second-restored")
 proof=adb("shell","dumpsys","package",pkg).decode()
 assert "android.permission.INTERNET" not in proof and "android.permission.WRITE_EXTERNAL_STORAGE" not in proof
 (OUT/f"ledger-{i}-apk-sha.txt").write_text(hashlib.sha256(apk.read_bytes()).hexdigest())
 print("PASS actual Android composed app",i,flush=True)
