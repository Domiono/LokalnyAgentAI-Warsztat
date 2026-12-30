"""End-to-end Android project scenarios on disposable synthetic data."""
from android_controls import verify_project, adb, capture, dump, node, tap, wait_for, send_text, OUT, last_turn
from scenarios import cases, fixtures, FILE_PAIRS
import sys, tempfile, time, re, xml.etree.ElementTree as ET
from pathlib import Path

adb('shell','mkdir','-p','/sdcard/Documents/BobQA')
suite=sys.argv[1]
with tempfile.TemporaryDirectory() as tmp:
    fixtures(Path(tmp),suite)
    for f in Path(tmp).iterdir():
        adb("push", str(f), "/sdcard/Documents/BobQA/"+f.name)
adb('shell','am','start','-W','-n','pl.localagent.ai.bob/pl.localagent.ai.MainActivity')
def reveal(text):
 for _ in range(8):
  root=ET.fromstring(dump())
  found=next((n for n in root.iter('node') if text in n.get('text','')),None)
  if found is not None:return found
  scroll=next(n for n in root.iter('node') if n.get('class')=='android.widget.ScrollView')
  a,b,c,d=map(int,re.findall(r'\d+',scroll.get('bounds','')));assert d-b>100
  x=(a+c)//2
  # Overlap adjacent views, preventing a fling past the narrow caption of a tall image.
  adb('shell','input','swipe',str(x),str(b+(d-b)//4),str(x),str(b+3*(d-b)//4),'900')
  time.sleep(1)
 capture('unrevealed');raise RuntimeError('Missing actual chat text: '+text)
time.sleep(8)
capture('before-picker')
for attempt in range(4):
 root=ET.fromstring(dump())
 if any('documentsui' in n.get('package','') for n in root.iter('node')):break
 tap(node('Projekt:'));time.sleep(4);capture('picker-attempt-'+str(attempt))
folder=node('BobQA');capture('saf-picker')
chooser=wait_for(lambda r:next((n for n in r.iter('node') if 'USE THIS FOLDER' in n.get('text','').upper() and n.get('enabled')=='true'),None),timeout=45)
tap(chooser)
confirmation=wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper()=='ALLOW'),None),timeout=35)
tap(confirmation)
node('Projekt: BobQA');capture('saf-granted')

if suite=="trwalosc":
    import android_soak059
    android_soak059.run()
    sys.exit(0)

for n, row in enumerate(cases(suite)):
    value = row['input']
    assert value.isascii() and len(value)<=170 and (row['expect']!=value if row.get('exact') else row['expect'] not in value)
    send_text(value)
    try:
        # Match a displayed result, never the editable text.
        def displayed(root):
            matches=[node for node in root.iter('node') if
                     node.get("class")=="android.widget.TextView" and
                     (row['expect'] == node.get('text','') if row.get('exact') else row['expect'] in node.get('text',''))]
            return matches[-1] if matches else None
        found = wait_for(displayed, timeout=36)
    except RuntimeError:
        if row.get("initial_caption"):
            raise
        found = reveal(row['expect'])
    assert row['expect'] in found.get('text','')
    if row.get('exact'): assert row['expect'] == found.get('text','')
    pair=last_turn(row["expect"],exact=row.get("exact",False),
              omitted=value if suite=="obrazy" and "000 000 000" in value else None)
    from turn_fingerprint059 import record
    record("android",suite,n,row,pair)
    if suite=="ustawienia":
        import godot_timing059
        assert "FIXTURE_MARKER_GODOT" not in dump()
        assert adb("exec-out","cat","/sdcard/Documents/BobQA/project.godot")==godot_timing059.example()
    if suite=="trace_docs":
        from trace_fixtures import FILES,MARK
        assert MARK not in dump()
        assert MARK.encode() not in adb("exec-out","run-as","pl.localagent.ai.bob","cat","shared_prefs/private_agent.xml")
        assert all(adb("exec-out","cat","/sdcard/Documents/BobQA/"+name)==v for name,v in FILES.items())
    capture(suite+'-'+str(n))
    if row.get("apply"):
        save=row["apply"]=="save"
        file=row.get("file","Game.json")
        ORIGINAL,FIXED=FILE_PAIRS[file]
        def disk():
            return adb("exec-out","cat","/sdcard/Documents/BobQA/"+file)
        assert disk()==(ORIGINAL if save else FIXED)
        tap(node("Zapisz poprawkę"))
        modal=wait_for(lambda root: next((v for v in root.iter('node') if
            v.get("resource-id")=="android:id/button1" and v.get("text","").lower()==("zapisz" if save else "cofnij")),None))
        tap(modal)
        node("Zapisano "+file if save else "Cofnięto poprawkę w "+file)
        assert disk()==(FIXED if save else ORIGINAL)
        print("PASS disk byte comparison",row["apply"],flush=True)
    if row.get("restart"):
        from android_resume059 import pid,start
        start(pid())
        verify_project()
        assert last_turn(row["expect"],submitted=value,exact=row.get("exact",False))==pair
        print("PASS actual Android restart after saved regression",n,flush=True)
    print("PASS Android UI", suite, n, row["expect"], flush=True)
