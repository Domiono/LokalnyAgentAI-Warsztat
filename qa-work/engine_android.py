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

from android_controls import adb, tap, node, send_text, wait_for, OUT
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


def start_button():
    # The status label also contains the same words when the model is already installed.
    button=wait_for(lambda root:next((n for n in root.iter("node")
        if n.get("class")=="android.widget.Button" and n.get("text")=="Włącz rozmowę"
        and n.get("enabled")=="true" and n.get("clickable")=="true"),None))
    tap(button)


def control(text):
    return wait_for(lambda root:next((n for n in root.iter("node")
        if n.get("text","").casefold()==text.casefold()),None),timeout=30)


def await_model():
    def status(root):
        items=[v.get("text","") for v in root.iter("node")]
        for flag in ("Za mało wolnego RAM-u","Za mało dostępnej pamięci","Brak wykonywalnego",
                     "Błąd:", "Silnik zakończył działanie","Rozmowa gotowa"):
            if any(flag in item for item in items):
                return flag
        return None
    outcome=wait_for(status,150)
    assert outcome=="Rozmowa gotowa",outcome


def guard_memory():
    current=available()
    print("available before load (KiB)",current,flush=True)
    assert current*1024<=5_000_000_000, "trial exceeded free-memory target"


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
    seed=ET.Element("map")
    ET.SubElement(seed,"string",name="selected_model").text=PROFILE.filename
    # More than 3,072 tokens before trimming, but under the historical character ceiling.
    old=[{"role":"user","content":"Żółć, ćma, świt! "*195},
         {"role":"assistant","content":"Łąka, wąż i żółw. "*185}]
    ET.SubElement(seed,"string",name="chat_history").text=json.dumps(old,ensure_ascii=False)
    ET.ElementTree(seed).write(p,encoding="utf-8")
    with p.open("rb") as f:
        put(PREF,f)
    adb("shell","am","start","-W","-n",PACKAGE+"/pl.localagent.ai.MainActivity")
    node("Bielik")
    guard_memory()
    if os.getenv("BOB_TRIAL_MODE")=="limited":
        start_button()
        control("Za mało wolnego RAM-u")
        assert child() is None
        tap(control("Zamknij inne aplikacje"))
        chat("Przelicz 180 l/h na l/min","180 l/h = 3 l/min.")
        assert child() is None
        check_model()
        print("PASS insufficient RAM, preserved weights, still using offline tools",flush=True)
        return
    records=[]
    assert not child()
    previous_text = None
    for i in range(3):
        start=time.monotonic()
        if i==0:
            start_button()
            await_model()
        else:
            guard_memory()
        prompt=("Napisz jedno krotkie zdanie o lesie. Odpowiedz w pieciu slowach." if i==1
                else "Napisz opis lasu w pieciu slowach.")
        length=chat(prompt)
        from writing_evidence059 import writing_evidence
        response = history()[-1]["content"]
        words = len(response.split())
        response_checks = writing_evidence(response, previous=previous_text)
        previous_text = response
        elapsed=time.monotonic()-start
        pid=child()
        assert pid and length, "did not get an inference through the managed engine"
        engine=sandbox("cat","cache/engine.log")
        assert "prompt eval time" in engine
        if i==0:
            rows=adb("logcat","-d","-v","raw","-s","BobTokenQA:I").decode().splitlines()
            counts=[int(v.strip()) for v in rows if v.strip().isdigit()]
            assert counts and max(counts)>3072
            print("PASS actual Android template and token count with long previous exchange",counts,flush=True)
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
        assert history()[:2]==old
        row=dict(cycle=i+1,cold_and_reply_with_ui_s=round(elapsed,2),
                 stop_with_ui_s=round(wait,2),chars=length,words=words,available_before_stop_KiB=before,
                 available_after_stop_KiB=after)
        row.update(response_checks)
        print("PASS Android chat and process lifecycle",row,flush=True)
        records.append(row)
        (OUT/"engine-android.json").write_text(json.dumps(records),encoding="utf-8")
    check_model()


if __name__=="__main__":
    main()
