"""After the memory UI test. Check a physical-keyboard shortcut and an unsent rotated draft."""
import json
import re
import shlex
import time
import xml.etree.ElementTree as ET
from android_controls import adb,capture,last_turn,wait_for,tap
from android_resume059 import PACKAGE,pid


def field(expected=None):
    return wait_for(lambda root: next((n for n in root.iter("node")
                    if n.get("class")=="android.widget.EditText" and n.get("package")==PACKAGE
                    and (expected is None or n.get("text")==expected)),None),timeout=30)


def enter(value):
    tap(field())
    for i in range(0,len(value),10):
        adb("shell","input","text",shlex.quote(value[i:i+10].replace(" ","%s")))
        time.sleep(.65)
    field(value)


def orientation(landscape):
    def matches(root):
        candidates=[n for n in root.iter("node") if n.get("package")==PACKAGE]
        if not candidates:
            return False
        x,y,w,h=map(int,re.findall(r"\d+",candidates[0].get("bounds")))
        return ((w-x)>(h-y))==landscape
    wait_for(matches,timeout=45)


def send_ctrl():
    adb("shell","input","keycombination","-t","100","KEYCODE_CTRL_LEFT","KEYCODE_ENTER")


def history():
    data=adb("exec-out","run-as",PACKAGE,"cat","shared_prefs/private_agent.xml")
    return json.loads(ET.fromstring(data).find("string[@name='chat_history']").text)


def run():
    assert adb("get-serialno").startswith(b"emulator-")
    assert any(adb("shell","getprop",key).strip()==b"1" for key in ("ro.kernel.qemu","ro.boot.qemu"))
    original=history()
    process=pid()
    command="Przelicz 540 l/h na l/min"
    enter(command)
    # Dismiss keyboard when one was raised, keeping the editor focused.
    if b"mInputShown=true" in adb("shell","dumpsys","input_method"):
        adb("shell","input","keyevent","KEYCODE_BACK")
    try:
        adb("shell","wm","user-rotation","lock","1")
        orientation(True)
        field(command)
        assert pid()==process and original==history()
        options=wait_for(lambda root:next((n for n in root.iter("node") if
                n.get("content-desc")=="Projekt i model rozmowy"),None),timeout=30)
        capture("landscape-input")
        tap(options)
        wait_for(lambda root:any(n.get("text","").startswith("Projekt: BobQA") for n in root.iter("node"))
                 and any(n.get("text","").startswith("Model:") for n in root.iter("node")),timeout=30)
        capture("compact-choices")
        tap(wait_for(lambda root:next((n for n in root.iter("node") if n.get("text","").lower()=="zamknij"),None)))
        field(command)
        assert history()==original
        print("PASS Android compact choices and draft",flush=True)
        adb("shell","wm","user-rotation","lock","0")
        orientation(False)
        field(command)
        assert pid()==process and original==history()
    finally:
        adb("shell","wm","user-rotation","free")
    tap(field(command))
    send_ctrl()
    wait_for(lambda root: any(n.get("class")=="android.widget.TextView" and
             "540 l/h = 9 l/min."==n.get("text") for n in root.iter("node")),timeout=35)
    last_turn("540 l/h = 9 l/min.",submitted=command,exact=True)
    assert len(history())==len(original)+2
    assert command not in field().get("text","")
    capture("portrait-ctrl")
    print("PASS Android rotation, retained draft, one Ctrl+Enter submit and one persisted response",flush=True)

    def button(title):
        return wait_for(lambda root:next((n for n in root.iter("node") if
                n.get("class")=="android.widget.Button" and n.get("text")==title),None),timeout=35)
    prior=history()
    label="Edytuj kopię ostatniej wiadomości"
    tap(button("Co możesz teraz zrobić?"))
    tap(button(label))
    field(command)
    assert history()==prior
    if b"mInputShown=true" in adb("shell","dumpsys","input_method"):
        adb("shell","input","keyevent","KEYCODE_BACK")
    adb("shell","input","keyevent","KEYCODE_MOVE_END")
    adb("shell","input","keyevent","KEYCODE_DEL")
    field(command[:-1])
    tap(button("Co możesz teraz zrobić?"))
    tap(button(label))
    field(command[:-1])
    assert history()==prior
    print("PASS Android recall, no automatic send, modified draft and history preserved",flush=True)



if __name__=="__main__":
    run()
