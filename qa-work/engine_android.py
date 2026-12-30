"""Verify the Android app's own native engine, not an external server.
Only runs in a newly-created disposable CI emulator. Never attach a real phone.
"""
import json
import os
from pathlib import Path
import shlex
import subprocess
import time
import xml.etree.ElementTree as ET

from android_controls import adb, tap, node, send_text, OUT
from engine_desktop import PROFILES

PACKAGE="pl.localagent.ai.bob"
PROFILE=PROFILES["bielik15"]
PREF="shared_prefs/private_agent.xml"


def sandbox(*cmd):
    return adb("shell","run-as",PACKAGE,*cmd).decode("utf-8","replace").strip()


def put(target,fp):
    cmd="run-as "+PACKAGE+" sh -c "+shlex.quote("cat > "+target)
    subprocess.run(["adb","shell","-T",cmd],stdin=fp,timeout=350,check=True)


def check_model():
    assert sandbox("sha256sum","files/"+PROFILE.filename).split()[0]==PROFILE.sha


def history():
    data=sandbox("cat",PREF)
    doc=ET.fromstring(data)
    node=doc.find("string[@name='chat_history']")
    return json.loads(node.text) if node is not None else []


def child():
    parent=adb("shell","pidof",PACKAGE).strip().decode()
    table=adb("shell","ps","-A","-o","PID,PPID,NAME").decode().splitlines()
    result=[row.split()[0] for row in table if len(row.split())>=3 and row.split()[1]==parent]
    # The app opens at most one native engine and no unrelated executables.
    assert len(result)<=1, "overlapping native processes"
    return result[0] if result else None


def available():
    return int(next(row.split()[1] for row in adb("shell","cat","/proc/meminfo").decode().splitlines()
                    if row.startswith("MemAvailable:")))


def chat(prompt,expected=None):
    start=time.monotonic()
    size=len(history())
    send_text(prompt)
    while time.monotonic()-start<440:
        time.sleep(2)
        rows=history()
        if len(rows)>=size+2 and rows[-1]["role"]=="assistant":
            assert rows[-2]["role"]=="user" and rows[-2]["content"]==prompt
            result=rows[-1]["content"].strip()
            assert result and not result.startswith(("Nie udało","Błąd:", "Nie mogę uruchomić"))
            if expected:
                assert expected in result, "unexpected tool answer"
            return len(result)
    raise RuntimeError("no response before deadline")


def main():
    if os.getenv("GITHUB_ACTIONS")!="true" or adb("shell","getprop","ro.kernel.qemu").strip()!=b"1":
        raise RuntimeError("new CI emulator required")
    assert adb("get-serialno").startswith(b"emulator-")
    assert not sandbox("ls","-A","files") if "files" in sandbox("ls","-A").split() else True
    assert "private_agent.xml" not in sandbox("ls","-R")
    sandbox("mkdir","-p","files","shared_prefs")
    with open(PROFILE.filename,"rb") as model:
        put("files/"+PROFILE.filename,model)
    check_model()
    p=Path("seed.xml")
    p.write_text('<map><string name="selected_model">'+PROFILE.filename+'</string></map>',encoding="utf-8")
    with p.open("rb") as f:
        put(PREF,f)
    adb("shell","am","start","-W","-n",PACKAGE+"/pl.localagent.ai.MainActivity")
    node("Bielik")
    print("available before first load (KiB)",available(),flush=True)
    records=[]
    assert not child()
    for i in range(3):
        start=time.monotonic()
        if i==0:
            tap(node("Włącz rozmowę"))
            node("Rozmowa gotowa")
        length=chat("Napisz opis lasu w pieciu slowach.")
        elapsed=time.monotonic()-start
        pid=child()
        assert pid and length, "did not get an inference through the managed engine"
        engine=sandbox("cat","cache/engine.log")
        assert "/v1/chat/completions" in engine and "200" in engine
        del engine
        before=available()
        stop=time.monotonic()
        chat("Zwolnij model z RAM","Zatrzymałem lokalny model.")
        wait=time.monotonic()-stop
        assert child() is None
        after=available()
        chat("Zwolnij model z RAM","Lokalny model jest już wyłączony.")
        chat(f"Przelicz {180+i*60} l/h na l/min",f"{180+i*60} l/h = {3+i} l/min.")
        assert child() is None
        assert int(sandbox("stat","-c","%s","files/"+PROFILE.filename))==PROFILE.size
        row=dict(cycle=i+1,cold_and_reply_with_ui_s=round(elapsed,2),
                 stop_with_ui_s=round(wait,2),chars=length,available_before_stop_KiB=before,
                 available_after_stop_KiB=after)
        print("PASS Android chat and process lifecycle",row,flush=True)
        records.append(row)
        (OUT/"engine-android.json").write_text(json.dumps(records),encoding="utf-8")
    check_model()


if __name__=="__main__":
    main()
