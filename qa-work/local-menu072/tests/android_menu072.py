"""Actual QA-only disposable Android UI: universal menu + old owner/project ticket replay."""
import os,time,json,re,xml.etree.ElementTree as ET,unicodedata
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,last_turn,OUT
from android_input065 import send_exact
from fresh_menu_fixture import FILES,OTHER,GOAL,EXPECT
assert os.environ.get("BOB_DISPOSABLE_HISTORY")=="1" and adb("get-serialno").startswith(b"emulator-")
for folder,files in (("BobQA",FILES),("BobQA2",OTHER)):
    root="/sdcard/Documents/"+folder;adb("shell","mkdir","-p",root)
    for name,value in files.items():
        f=OUT/(folder+"-"+name);f.write_bytes(value.encode());adb("push",str(f),root+"/"+name)
adb("shell","am","start","-W","-n","pl.localagent.ai.bob/pl.localagent.ai.MainActivity");time.sleep(8)
def history():
    for _ in range(10):
        raw=adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
        try:
            e=ET.fromstring(raw).find("string[@name='chat_history']")
            return json.loads(e.text) if e is not None else []
        except (ET.ParseError,ValueError):time.sleep(.4)
    raise RuntimeError("No current synthetic history")
def reveal(text):
    for _ in range(12):
        current=ET.fromstring(dump())
        for n in reversed(list(current.iter("node"))):
            if text in n.get("text","") or text in n.get("content-desc",""):
                a,b,c,d=map(int,re.findall(r"\d+",n.get("bounds","")))
                if c>a and d>b:return n
        scroll=next(n for n in current.iter("node") if n.get("class")=="android.widget.ScrollView")
        a,b,c,d=map(int,re.findall(r"\d+",scroll.get("bounds","")));x=(a+c)//2
        adb("shell","input","swipe",str(x),str(b+(d-b)*3//4),str(x),str(b+(d-b)//4),"450");time.sleep(.8)
    capture("menu-unrevealed");raise RuntimeError("New menu UI not visible "+text)
def events():
    raw=adb("logcat","-d","-v","threadtime","-s","BobLocalTool072:I").decode("utf8","replace")
    return [m.group(1) for line in raw.splitlines() if (m:=re.search(r"BobLocalTool072\s*:\s*(scan|held|read:[A-Za-z0-9_./-]+\.py)$",line.strip()))]
def project(name):
    def trigger(r):
        for n in r.iter("node"):
            if n.get("text","").startswith("Projekt:"):return ("direct",n)
            if n.get("content-desc")=="Projekt i model rozmowy":return ("compact",n)
    mode,n=wait_for(trigger);tap(n)
    if mode=="compact":tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").startswith("Projekt:")),None)))
    tap(wait_for(lambda r:next((n for n in r.iter("node") if "USE THIS FOLDER" in n.get("text","").upper() and n.get("enabled")=="true"),None)))
    tap(wait_for(lambda r:next((n for n in r.iter("node") if n.get("text","").upper()=="ALLOW"),None)))
    # Exact ProjectSelection.label (including the observed control suffix).
    expected="Projekt: "+name+" · Zmień"
    mode,n=wait_for(trigger)
    if mode=="compact":
        tap(n);wait_for(lambda r:any(x.get("text")==expected for x in r.iter("node")));tap(node("Zamknij"))
    else:assert n.get("text")==expected,n.attrib
    capture("project-"+name)
def send(q):
    typed="".join(c for c in unicodedata.normalize("NFKD",q.replace("ł","l").replace("Ł","L")) if not unicodedata.combining(c));assert typed.isascii()
    send_exact(typed);last_turn("",submitted=typed);return typed
def menu():
    before=history();count=events();tap(reveal("Co możesz teraz zrobić?"));reveal("Narzędzie lokalne (nie wymaga modelu)")
    assert history()==before and events()==count
def held(label):
    before=history();count=events();tap(reveal(label))
    wait_for(lambda r:any("Zakres wyboru zmienił się" in n.get("text","") for n in r.iter("node")))
    assert events()==count+["held"] and history()==before,(events(),count,history())
def no_reads():
    assert not any(e=="scan" or e.startswith("read:") for e in events()),events()
project("BobQA");adb("logcat","-c")
send(GOAL);no_reads();menu();capture("menu-open")
before=history();tap(reveal("Nie teraz"));assert history()==before;no_reads()
menu()
# Actual picker grants another folder; QA-only stale callback invokes same real chooser method.
project("BobQA2");menu();held("QA: ponów stary wybór");no_reads()
project("BobQA");menu();held("QA: ponów stary wybór");no_reads()
# Same-project new turn changes owner; current menu must stay valid after rejecting old callback.
send("Co potrafisz?");menu();held("QA: ponów stary wybór");no_reads()
before=history();prior_events=events();tap(reveal("Sprawdź połączenia funkcji Python"))
label="Sprawdź połączenia funkcji Python (tylko odczyt wybranego projektu)."
_,answer=last_turn("Powiązane wywołania Python",submitted=label)
assert all(x in answer for x in EXPECT),answer
assert "Kandydat do oceny" not in answer and "nie przyczynę całej awarii" in answer
actual=history();assert len(actual)==len(before)+2 and actual[-1]["anchor"]["kind"]=="project_read"
expected=["scan"]+["read:"+p for p in sorted(FILES)]*2
assert events()==prior_events+expected,(events(),prior_events,expected)
reveal("Powiązane wywołania Python");capture("menu-result")
assert not any("Zapisz poprawkę" in n.get("text","") for n in ET.fromstring(dump()).iter("node"))
menu();held("QA: ponów wykorzystany wybór")
assert events()==prior_events+expected+["held"]
for folder,files in (("BobQA",FILES),("BobQA2",OTHER)):
    for path,value in files.items():assert adb("exec-out","cat","/sdcard/Documents/"+folder+"/"+path)==value.encode()
(OUT/"manual-menu-events.json").write_text(json.dumps(events(),indent=2),encoding="utf8")
(OUT/"manual-menu-answer.txt").write_text(answer,encoding="utf8")
print("PASS actual Android universal menu, no prereads, stale owner/project callbacks held, current selected four files exactly 4 reads+4 rechecks, replay rejected; no project writes/save action")
