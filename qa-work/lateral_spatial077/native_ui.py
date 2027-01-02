"""Synthetic actual ordinary compact Workshop UI. Explicit reviewed inputs, no model inference."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,OUT
from host_stream075 import Stream
from audit_glb import audit
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554'
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DOC='com.google.android.documentsui';NAME='Bob-lateral077-test.glb'
FIXTURE=json.loads((Path(__file__).parent/'locked-native-fixture.json').read_text())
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
   r2=snap();same=[n for n in r2.iter('node') if n.get('package')==PKG and n.get('class')=='android.widget.ScrollView' and visible(n)];assert len(same)==1 and same[0].get('bounds')==sv[0].get('bounds'),'scroll owner/bounds changed';x,y,z,w=map(int,re.findall(r'\d+',same[0].get('bounds','')));a=y+(w-y)//4;b=w-(w-y)//4;adb('shell','input','swipe',str((x+z)//2),str(b if direction==1 else a),str((x+z)//2),str(a if direction==1 else b),'350');time.sleep(.4)
 return wait_for(lambda r:find(r,label,kind,package),timeout=15)
def fresh(q,label,kind=None,package=PKG):
 r=snap();n=find(r,label,kind,package);assert n is not None and n.get('bounds')==q.get('bounds') and n.get('enabled')=='true';return n
def click(label):
 q=locate(label);tap(fresh(q,label));time.sleep(.4)
def enter(label,value):
 i=locate(label,'android.widget.EditText');before=i.get('text');value=str(value)
 assert i.get('enabled')=='true'
 if before==value:return
 # Do not type unless exact target field actually focused, no broad keyboard workaround.
 tap(fresh(i,label,'android.widget.EditText'));time.sleep(.4);r=snap();q=find(r,label,'android.widget.EditText');assert q is not None and len([n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('focused')=='true'])==1 and q.get('focused')=='true' and q.get('text')==before,(label,'focus mismatch');adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',value);time.sleep(.5);r=snap();q=find(r,label,'android.widget.EditText');assert q is not None and q.get('focused')=='true' and q.get('text')==value,(label,'value/focus after write');adb('shell','input','keyevent','4');time.sleep(.4);assert locate(label,'android.widget.EditText').get('text')==value

def pick(label,value):
 q=locate(label,'android.widget.Spinner');tap(fresh(q,label,'android.widget.Spinner'));v=wait_for(lambda r:find(r,value,package=PKG),timeout=15);tap(fresh(v,value));q=locate(label,'android.widget.Spinner');assert any(x.get('text')==value for x in q.iter('node'))
def menu():click('Narzędzia i ustawienia');click('Warsztat 3D lokalnie (test)')
def all_glb():return sorted(p for p in adb('shell','find','/sdcard/Documents','/sdcard/Download','-name','*.glb').decode().splitlines() if p)
def save():
 assert not all_glb();click('Zapisz GLB…');i=wait_for(lambda r:find(r,'Bob-model-3D.glb','android.widget.EditText',DOC),timeout=25);tap(fresh(i,'Bob-model-3D.glb','android.widget.EditText',DOC));adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',NAME);wait_for(lambda r:find(r,NAME,'android.widget.EditText',DOC),timeout=20)
 def save_button(r):
  hits=[q for q in r.iter('node') if q.get('package')==DOC and q.get('class')=='android.widget.Button' and q.get('text','').upper() in ('SAVE','ZAPISZ') and q.get('enabled')=='true' and visible(q)];return hits[0] if len(hits)==1 else None
 old=wait_for(save_button,timeout=20);r=snap();new=save_button(r);assert new is not None and new.get('bounds')==old.get('bounds') and find(r,NAME,'android.widget.EditText',DOC) is not None;tap(new);locate('Zapisano GLB i sprawdzono dokładne bajty.');capture('lateral-saved');p=all_glb();assert len(p)==1 and p[0].endswith('/'+NAME);raw=adb('exec-out','cat',p[0]);assert len(raw)<500000;proof=audit(raw,FIXTURE,True);(OUT/'lateral-saved.glb').write_bytes(raw);(OUT/'lateral-glb-audit.json').write_text(json.dumps(proof,indent=2,sort_keys=True));return p[0],raw

def main(stream):
 adb('shell','wm','size','1080x2400');adb('shell','wm','density','240')
 p=stream.begin('default_off_and_cancel');adb('shell','am','start','-W','-n',ACT);assert not all_glb();menu();locate('Włączyć lokalny warsztat 3D?');capture('lateral-default-off');click('Włącz');click('Proste części — bez pól technicznych');locate('Sprawdź dokładny plan');click('Anuluj');stream.end(p)
 p=stream.begin('typed_gap_hold_then_repair');menu();click('Proste części — bez pól technicznych');locate('Sprawdź dokładny plan');click('Dodaj prostą część');locate('Parametry jednej części');click('Dodaj otwór przelotowy');locate('Otwór przelotowy');pick('Kształt otworu','Prostokątny');enter('Środek otworu X względem części (cm)',-5);click('Potwierdź otwór');click('Potwierdź część');click('Dodaj prostą część');enter('Szerokość / średnica (cm)',10);enter('Środek części X (cm)',21);click('Potwierdź część');click('Dodaj prostą część');enter('Głębokość prostopadłościanu (cm)',8);enter('Środek części Y (cm)',14);click('Potwierdź część');click('Dodaj styk części');pick('Kierunek styku','Bokami wzdłuż X');click('Potwierdź styk');click('Dodaj styk części');pick('Kierunek styku','Bokami wzdłuż Y');pick('Druga część','czesc3');click('Potwierdź styk');click('Sprawdź dokładny plan');locate('Nie potwierdziłem zestawu. Sprawdź wymiary, otwory oraz styki; części nie mogą się nakładać. Niczego nie uruchomiono.');capture('lateral-gap-held');assert not all_glb();click('Zmień część czesc2');enter('Środek części X (cm)',20);click('Potwierdź część');capture('lateral-typed');click('Sprawdź dokładny plan');locate('Uruchomić lokalny zestaw części?');capture('lateral-reviewed');assert not all_glb();stream.end(p)
 p=stream.begin('explicit_initial_preview');click('Uruchom lokalnie');locate('Zweryfikowana geometria modelu 3D','android.widget.ImageView');capture('lateral-initial-preview');assert not all_glb();stream.end(p,verified=3)
 p=stream.begin('explicit_material_pivot_revision');click('Zmień część');locate('Sprawdź zmianę części');pick('Część do zmiany','czesc2');enter('Nowa metaliczność (0–100%)',65);enter('Nowy punkt obrotu X (cm)',1);click('Sprawdź zmianę części');locate('Uruchomić lokalny zestaw części?');capture('lateral-revision-reviewed');assert not all_glb();stream.end(p)
 p=stream.begin('explicit_changed_only_preview_save');click('Uruchom lokalnie');locate('Zweryfikowana geometria modelu 3D','android.widget.ImageView');capture('lateral-revised-preview');path,raw=save();stream.end(p,verified=1)
 p=stream.begin('restart_disable_preserve_exact_export');adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);locate('Narzędzia i ustawienia');assert find(snap(),'Zweryfikowana geometria modelu 3D','android.widget.ImageView') is None;menu();click('Wyłącz test');menu();locate('Włączyć lokalny warsztat 3D?');capture('lateral-disabled');click('Nie');assert all_glb()==[path] and adb('exec-out','cat',path)==raw;stream.end(p);stream.finish();print('PASS_NATIVE_LATERAL077 typed X/Y, gap hold, actual 3+1 workers, independently verified explicit SAF GLB/restart; no model inference',flush=True)

adb('logcat','-c');stream=Stream(adb,OUT/'lateral-host-stream.json')
try:main(stream)
except BaseException:
 try:capture('lateral-first-failure')
 except Exception:pass
 raise
finally:stream.close()
