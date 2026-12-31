"""Actual generated calculator APK UI on disposable emulator; no user install."""
import os,sys,time,shlex,hashlib
from pathlib import Path
from android_controls import adb,tap,wait_for,capture,OUT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from native_calc_fixture069 import SPECS
from native_calc069 import package_for
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
target=Path(os.environ["BOB_CALC_QA_DIR"])
for i,spec in enumerate(SPECS,1):
 pkg=package_for(spec);apk=target/f"calc-{i}.apk"
 assert b"Success" in adb("install",str(apk),timeout=120)
 adb("shell","am","start","-W","-n",pkg+"/pl.bob.calc.CalcActivity")
 def field(name):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.EditText" and n.get("content-desc")==name),None))
 def fill(name,value):
  tap(field(name));adb("shell","input","keycombination","113","29");adb("shell","input","keyevent","67");adb("shell","input","text",shlex.quote(value))
  wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.EditText" and n.get("content-desc")==name and n.get("text")==value),None))
 def seen(text):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("text")==text),None))
 def calculate(values,expected,label):
  for k,v in zip(spec["names"],values):fill(k,v)
  adb("shell","input","keyevent","4");time.sleep(.4)
  tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and n.get("class")=="android.widget.Button" and n.get("text","").casefold()=="oblicz"),None)))
  seen(expected);capture(label)
 seen("Wzór: "+spec["formula"])
 if i==1:
  calculate(["12.50","3","7"],"Wynik: 44.5","calc-1-result")
  calculate(["0.1","3","0.2"],"Wynik: 0.5","calc-1-decimal")
 else:
  calculate(["10","2","4"],"Wynik: 2","calc-2-result")
  calculate(["1","0","3"],"Wynik: 0.333333","calc-2-round")
  calculate(["10","2","0"],"Nie można dzielić przez zero.","calc-2-zero")
 proof=adb("shell","dumpsys","package",pkg).decode()
 assert "android.permission.INTERNET" not in proof and "android.permission.WRITE_EXTERNAL_STORAGE" not in proof
 (OUT/f"calc-{i}-apk-sha.txt").write_text(hashlib.sha256(apk.read_bytes()).hexdigest())
 print("PASS actual Android calculator",i,flush=True)
