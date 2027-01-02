"""Inert actual API35 visible Workshop context-only fixture. No worker/GLB/model."""
import os,re,time,json,shutil,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,OUT
from android_input065 import send_exact
from host_stream_zero079 import Stream
D=Path(__file__).parent; F=json.loads((D.parent/'locked-fixture.json').read_text());GOAL=F['goal'];FOLLOW=F['followups'];RETIRE=F['discard_followup'];NOTICE=F['selected_notice'];PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity'
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_CONTEXT079_QA')=='1' and os.getenv('ANDROID_SERIAL')=='emulator-5554'
assert Path(shutil.which('adb')).resolve()==(Path(os.environ['ANDROID_HOME'])/'platform-tools/adb').resolve(strict=True) and adb('get-serialno').strip()==b'emulator-5554'
def visible(n):
 b=list(map(int,re.findall(r'\d+',n.get('bounds',''))));return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def snap():return ET.fromstring(dump())
def only(r,text,kind=None):
 # Android native dialog buttons are all-caps (IME/UI theme), as observed in the exact failed XML.
 # Only button labels use exact casefold equality. Context TextView/EditText remain byte-exact.
 def matches(n):
  labels=(n.get('text',''),n.get('content-desc',''))
  return text.casefold() in tuple(x.casefold() for x in labels) if n.get('class')=='android.widget.Button' else text in labels
 q=[n for n in r.iter('node') if n.get('package')==PKG and visible(n) and (kind is None or n.get('class')==kind) and matches(n)];return q[0] if len(q)==1 else None
def scroll(r,direction):
 a=[n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and visible(n)];
 if len(a)!=1:return False
 b=[n for n in snap().iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and visible(n)];assert len(b)==1 and b[0].get('bounds')==a[0].get('bounds');x,y,z,w=map(int,re.findall(r'\d+',a[0].get('bounds','')));start=y+(w-y)//4;end=w-(w-y)//4;adb('shell','input','swipe',str((x+z)//2),str(end if direction>0 else start),str((x+z)//2),str(start if direction>0 else end),'400');time.sleep(.4);return True
def locate(text,kind=None):
 for direction in (1,-1):
  for _ in range(7):
   r=snap();q=only(r,text,kind)
   if q is not None:return q
   if not scroll(r,direction):break
 return wait_for(lambda r:only(r,text,kind),timeout=15)
def click(text,kind=None):
 q=locate(text,kind);fresh=only(snap(),text,kind);assert fresh is not None and fresh.get('bounds')==q.get('bounds') and fresh.get('enabled')=='true';tap(fresh);time.sleep(.4)
def send(text,marker):
 send_exact(text)
 for i in range(16):
  r=snap();rows=[n.get('text','') for n in r.iter('node') if n.get('package')==PKG and visible(n) and n.get('text')];matches=[j for j,v in enumerate(rows) if v==text]
  if matches and any(marker in v for v in rows[matches[-1]+1:]):return
  if not scroll(r,1):time.sleep(.5)
 raise AssertionError('missing actual new user/assistant turn')
def menu():click('Narzędzia i ustawienia');click('Warsztat 3D lokalnie (test)')
def label(mods):return 'Cel z rozmowy: „'+GOAL+'”.'+(' Potwierdzone nawiązania: '+'; '.join('„'+m+'”' for m in mods)+'.' if mods else '')+' Parametry dobierasz ręcznie; nie zostały automatycznie odczytane ani zastosowane.'
def no_glb():assert not adb('shell','find','/sdcard/Documents','/sdcard/Download','-name','*.glb').strip()
def open_form(expected):
 menu();click('Proste części — bez pól technicznych');q=locate(expected,'android.widget.TextView');assert q.get('text')==expected;locate('Sprawdź dokładny plan');r=snap();assert not any(n.get('package')==PKG and visible(n) and n.get('text','').startswith(('Zmień część ','Usuń część ','Usuń styk ')) for n in r.iter('node'));assert only(r,'Uruchom lokalnie') is None;return q
def choose_continue(mods):
 click('Kontynuuj ten sam cel','android.widget.Button');expected=NOTICE+' · Cel: '+GOAL+' · Potwierdzone nawiązanie (bez uruchamiania): '+' • '.join(mods);q=locate(expected,'android.widget.TextView');assert q.get('text')==expected

def main(stream):
 start=time.monotonic();adb('shell','wm','size','1080x2400');adb('shell','wm','density','240')
 phase=stream.begin('default_off_and_cancel');adb('shell','am','start','-W','-n',ACT);no_glb();menu();locate('Włączyć lokalny warsztat 3D?');capture('context079-off');click('Włącz');click('Proste części — bez pól technicznych');locate(F['manual_label'],'android.widget.TextView');click('Anuluj');stream.end(phase)
 phase=stream.begin('two_selected_refinements');send(GOAL,'Nie powstał model 3D');send(FOLLOW[0],'Ostatnie niezakończone polecenie');choose_continue(FOLLOW[:1]);open_form(label(FOLLOW[:1]));capture('context079-one');click('Anuluj');send(FOLLOW[1],'Ostatnie niezakończone polecenie');choose_continue(FOLLOW);open_form(label(FOLLOW));capture('context079-two');click('Dodaj prostą część');locate('Parametry jednej części');fields=[locate(k,'android.widget.EditText').get('text') for k in ('Krótka nazwa części (bez spacji)','Szerokość / średnica (cm)','Głębokość prostopadłościanu (cm)','Wysokość (cm)')];assert fields==F['manual_defaults'];capture('context079-default-fields');click('Anuluj');locate(label(FOLLOW),'android.widget.TextView');click('Anuluj');no_glb();stream.end(phase)
 phase=stream.begin('retirement_and_disable');send(RETIRE,'Ostatnie niezakończone polecenie');click('Zakończ ten cel','android.widget.Button');locate('Zakończono niezrealizowany cel. Historia pozostała; niczego nie uruchomiono ani nie usunięto.','android.widget.TextView');open_form(F['manual_label']);capture('context079-retired');click('Anuluj');menu();click('Wyłącz test');menu();locate('Włączyć lokalny warsztat 3D?');click('Nie');no_glb();stream.end(phase);stream.finish();assert time.monotonic()-start<360
 print('PASS_NATIVE_CONTEXT079 actual visible root+two selected refinements, unchanged manual defaults, cancel/retire/default-off, zero workers and GLB; no model',flush=True)
adb('logcat','-c');stream=Stream(adb,OUT/'context079-host-stream.json')
try:main(stream)
except BaseException:
 try:capture('context079-first-failure')
 except Exception:pass
 raise
finally:stream.close()
