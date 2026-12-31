"""Actual signed generated timer APKs on a disposable emulator only."""
import os,sys,time,re,hashlib
from pathlib import Path
from android_controls import adb,tap,wait_for,capture,OUT
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"bob-python"))
from native_timer_fixture069 import PRESETS
from native_timer069 import package_for
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
target=Path(os.environ["BOB_TIMER_QA_DIR"])
for i,spec in enumerate(PRESETS,1):
 pkg=package_for(spec);apk=target/f"timer-{i}.apk"
 assert b"Success" in adb("install",str(apk),timeout=120)
 def launch():adb("shell","am","start","-W","-n",pkg+"/pl.bob.timer.TimerActivity")
 def matching(pred):return wait_for(lambda r:next((n for n in r.iter("node") if n.get("package")==pkg and pred(n)),None))
 def button(name):return matching(lambda n:n.get("class")=="android.widget.Button" and n.get("text","").casefold()==name.casefold())
 def seen(value):return matching(lambda n:n.get("text")==value)
 def seconds():
  n=matching(lambda n:n.get("content-desc")=="Czas" and re.fullmatch(r"\d\d:\d\d:\d\d",n.get("text","")))
  h,m,s=map(int,n.get("text").split(":"));return h*3600+m*60+s
 def choose(label):
  tap(matching(lambda n:n.get("class")=="android.widget.Spinner"))
  tap(matching(lambda n:n.get("text")==label))
 def fmt(s):return f"{s//3600:02d}:{s//60%60:02d}:{s%60:02d}"
 launch();seen("Minutnik i stoper");seen("Gotowy");assert seconds()==0
 # Real elapsed time and pause by observed button bounds before the measurement.
 st,pa=button("Start"),button("Pauza");tap(st);time.sleep(3.2);tap(pa);seen("Wstrzymano");value=seconds();assert 2<=value<=5,value
 time.sleep(2);assert seconds()==value
 adb("shell","am","force-stop",pkg);launch();seen("Wstrzymano");assert seconds()==value;capture(f"timer-{i}-pause-restored")
 tap(button("Reset"));assert seconds()==0
 longer=max(spec,key=lambda p:p["seconds"]);choose(longer["label"]+" ("+fmt(longer["seconds"])+")")
 assert seconds()==longer["seconds"]
 # Force-stop active countdown; same boot restores true elapsed time.
 st,pa=button("Start"),button("Pauza");tap(st);time.sleep(2.2);adb("shell","am","force-stop",pkg);time.sleep(2);launch();seen("Trwa pomiar");tap(pa);seen("Wstrzymano")
 remain=seconds();assert 1<=remain<=longer["seconds"]-3,(remain,longer)
 capture(f"timer-{i}-countdown-restored")
 tap(button("Reset"));shorter=min(spec,key=lambda p:p["seconds"]);choose(shorter["label"]+" ("+fmt(shorter["seconds"])+")")
 assert seconds()==shorter["seconds"];tap(button("Start"));time.sleep(shorter["seconds"]+1);seen("Zakończono");assert seconds()==0;capture(f"timer-{i}-countdown-finished")
 proof=adb("shell","dumpsys","package",pkg).decode()
 assert "android.permission.INTERNET" not in proof and "android.permission.WRITE_EXTERNAL_STORAGE" not in proof
 (OUT/f"timer-{i}-apk-sha.txt").write_text(hashlib.sha256(apk.read_bytes()).hexdigest())
 print("PASS actual Android elapsed state, pause, restart, countdown",i,flush=True)
