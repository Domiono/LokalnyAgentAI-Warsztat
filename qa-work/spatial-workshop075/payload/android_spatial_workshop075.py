"""Inert future actual production Workshop UI fixture; no model, no private reads, no activation."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,OUT
from host_stream075 import Stream
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('BOB_SPATIAL_WORKSHOP075_REVIEWED')=='1' and adb('get-serialno').strip()==b'emulator-5554'
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DOC='com.google.android.documentsui';GOLD='09a6061c4986012d3a84599e0c4787f46f896759b5d97aa9001b79d373319676';NAME='Bob-spatial-workshop075-qa.glb'
def sha(b):return hashlib.sha256(b).hexdigest()
def visible(n):
 b=list(map(int,re.findall(r'\d+',n.get('bounds',''))));return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def find(r,label,kind=None,package=PKG):
 hits=[n for n in r.iter('node') if n.get('package')==package and visible(n) and (kind is None or n.get('class')==kind) and label.casefold() in (n.get('text','').casefold(),n.get('content-desc','').casefold())];return hits[0] if len(hits)==1 else None
def snap():
 raw=dump();(OUT/'spatial-current.xml').write_text(raw);return ET.fromstring(raw)
def locate(label,kind=None,package=PKG):
 for direction in (1,-1):
  for _ in range(12):
   r=snap();q=find(r,label,kind,package)
   if q is not None:return q
   sv=[n for n in r.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and visible(n)]
   if len(sv)!=1:break
   x,y,z,w=map(int,re.findall(r'\d+',sv[0].get('bounds','')));a=y+(w-y)//4;b=w-(w-y)//4;adb('shell','input','swipe',str((x+z)//2),str(b if direction==1 else a),str((x+z)//2),str(a if direction==1 else b),'350');time.sleep(.4)
 return wait_for(lambda r:find(r,label,kind,package),timeout=15)
def click(label):tap(locate(label));time.sleep(.4)
def enter(label,value):
 i=locate(label,'android.widget.EditText');before=i.get('text');value=str(value)
 assert i.get('enabled')=='true'
 if before==value:return
 # Do not type unless exact target field actually focused, no broad keyboard workaround.
 tap(i);time.sleep(.4);r=snap();q=find(r,label,'android.widget.EditText');assert q is not None and len([n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('focused')=='true'])==1 and q.get('focused')=='true' and q.get('text')==before,(label,'focus mismatch');adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',value);time.sleep(.5);r=snap();q=find(r,label,'android.widget.EditText');assert q is not None and q.get('focused')=='true' and q.get('text')==value,(label,'value/focus after write');adb('shell','input','keyevent','4');time.sleep(.4);assert locate(label,'android.widget.EditText').get('text')==value

def pick(label,value):
 tap(locate(label,'android.widget.Spinner'));tap(wait_for(lambda r:find(r,value,package=PKG),timeout=15));q=locate(label,'android.widget.Spinner');assert any(x.get('text')==value for x in q.iter('node'))
def menu():click('Narzędzia i ustawienia');click('Warsztat 3D lokalnie (test)')
def all_glb():return sorted(p for p in adb('shell','find','/sdcard/Documents','/sdcard/Download','-name','*.glb').decode().splitlines() if p)
def names():return [p for p in all_glb() if p.endswith('/'+NAME)]
def save():
 click('Zapisz GLB…');i=wait_for(lambda r:find(r,'Bob-model-3D.glb','android.widget.EditText',DOC),timeout=30);tap(i);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',NAME);wait_for(lambda r:find(r,NAME,'android.widget.EditText',DOC),timeout=20);tap(wait_for(lambda r:next((q for q in r.iter('node') if q.get('package')==DOC and q.get('class')=='android.widget.Button' and q.get('text','').upper() in ('SAVE','ZAPISZ') and q.get('enabled')=='true' and visible(q)),None),timeout=25));locate('Zapisano GLB i sprawdzono dokładne bajty.');capture('spatial-workshop-saved');p=names();assert len(p)==1 and all_glb()==p;raw=adb('exec-out','cat',p[0]);assert sha(raw)==GOLD and len(raw)==11032;(OUT/'spatial-workshop-saved.glb').write_bytes(raw);(OUT/'geometry-export-proof.json').write_text(json.dumps({'sha256':sha(raw),'length':len(raw),'explicit_saf':True}));return raw

def main(stream):
 adb('shell','wm','size','1080x2400');adb('shell','wm','density','240');adb('shell','am','start','-W','-n',ACT);assert not all_glb();p=stream.begin('default_off_and_cancel_form');menu();locate('Włączyć lokalny warsztat 3D?');capture('spatial-workshop-default-off');click('Włącz');click('Proste części — bez pól technicznych');locate('Sprawdź dokładny plan');capture('spatial-workshop-empty');click('Anuluj');stream.end(p)
 p=stream.begin('cancel_review_zero_work');build_form();click('Anuluj');assert not all_glb();stream.end(p)
 p=stream.begin('explicit_compact_form_and_review');build_form();assert not all_glb();stream.end(p)
 p=stream.begin('explicit_run_and_save');click('Uruchom lokalnie');locate('Zweryfikowana geometria modelu 3D','android.widget.ImageView');capture('spatial-workshop-preview');raw=save();stream.end(p,verified=2)
 p=stream.begin('restart_no_replay_and_disable');adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);locate('Narzędzia i ustawienia');assert find(snap(),'Zweryfikowana geometria modelu 3D','android.widget.ImageView') is None;menu();click('Wyłącz test');menu();locate('Włączyć lokalny warsztat 3D?');capture('spatial-workshop-disabled');click('Nie');assert names() and all_glb()==names() and adb('exec-out','cat',names()[0])==raw;stream.end(p);stream.finish();print('PASS actual Workshop compact typed form edit, contact/analytic checks, owner-reviewed explicit run and exact save, restart no replay/default-off restored; no model inference',flush=True)

def build_form():
 menu();click('Proste części — bez pól technicznych');click('Dodaj prostą część');locate('Parametry jednej części');click('Potwierdź część');click('Dodaj prostą część');pick('Kształt części','Walec okrągły');enter('Szerokość / średnica (cm)',18);enter('Środek części Z (cm)',6);click('Dodaj otwór przelotowy');locate('Otwór przelotowy');click('Potwierdź otwór');click('Potwierdź część');click('Zmień część czesc2');enter('Metaliczność (0–100%)',80);click('Potwierdź część');click('Dodaj styk części');click('Potwierdź styk');capture('spatial-workshop-typed');click('Sprawdź dokładny plan');locate('Uruchomić lokalny zestaw części?');capture('spatial-workshop-reviewed')
stream=Stream(adb,OUT/'spatial-workshop-host-stream.json')
try:main(stream)
except BaseException:
 try:capture('spatial-workshop-first-failure')
 except Exception:pass
 raise
finally:stream.close()
