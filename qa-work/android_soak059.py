"""Verify every synthetic UI reply in a mixed Android session; only on disposable AVD."""
import json
import os
from pathlib import Path
import re
import tempfile
import time
import xml.etree.ElementTree as ET
from android_controls import verify_project, adb, capture, node, send_text, wait_for, last_turn, OUT
from android_resume059 import PACKAGE, pid, start
from mixed059 import turns, prepare, fingerprint, report, restart_after, check_history, COUNT

DIRECTORY="/sdcard/Documents/BobQA/"


def files_unchanged(expected):
    names=adb("shell","ls","-1",DIRECTORY).decode().splitlines()
    assert sorted(names)==sorted(expected)
    for name,original in expected.items():
        assert adb("exec-out","cat",DIRECTORY+name)==original, name


def snapshot(index,plan):
    raw=adb("exec-out","run-as",PACKAGE,"cat","shared_prefs/private_agent.xml")
    entry=ET.fromstring(raw).find("string[@name='chat_history']")
    rows=json.loads(entry.text)
    check_history(plan[:index],rows)
    memory=adb("shell","dumpsys","meminfo",PACKAGE).decode()
    match=re.search(r"TOTAL PSS:\s*(\d+)",memory)
    assert match, "process PSS missing"
    pss=int(match[1])
    assert pss>0, "missing sample"
    return dict(turn=index,pss_kib=pss,history_rows=len(rows),prefs_bytes=len(raw))


def visible(text,timeout=60):
    def displayed(root):
        active=[n for n in root.iter("node") if n.get("package")==PACKAGE]
        return (any(n.get("class")=="android.widget.TextView" and text in n.get("text","") for n in active)
                and any(n.get("class")=="android.widget.EditText" and n.get("enabled")=="true" for n in active))
    wait_for(displayed,timeout=timeout)


def run():
    assert os.getenv("BOB_DISPOSABLE_HISTORY")=="1"
    assert adb("get-serialno").startswith(b"emulator-")
    assert any(adb("shell","getprop",key).strip()==b"1" for key in ("ro.kernel.qemu","ro.boot.qemu"))
    with tempfile.TemporaryDirectory() as td:
        prepare(Path(td))
        originals=fingerprint(Path(td))
    files_unchanged(originals)
    plan=list(turns())
    assert len(plan)==COUNT
    times=[]
    samples=[]
    restarts=0
    current=pid()
    try:
        for i,row in enumerate(plan):
            start_time=time.monotonic()
            value,expected=row["input"],row["expect"]
            assert value.isascii() and expected not in value
            send_text(value)
            visible(expected)
            last_turn(expected,submitted=value)
            assert pid()==current, "unplanned process restart"
            times.append(time.monotonic()-start_time)
            print("PASS mixed Android UI",i+1,flush=True)
            if (i+1)%5==0 or restart_after(i):
                samples.append(snapshot(i+1,plan))
                report("android",times,samples)
            if (i+1)%10==0 or restart_after(i):
                files_unchanged(originals)
                capture("mixed-"+str(i+1))
            if restart_after(i):
                current=start(current)
                restarts+=1
                verify_project()
                visible(expected)
                last_turn(expected,submitted=value)
                samples.append(snapshot(i+1,plan))
        assert restarts==5 and len(times)==COUNT
        files_unchanged(originals)
        print("PASS actual Android mixed session, 100 turns, five restarts, retained history and unchanged files")
    finally:
        report("android",times,samples)
