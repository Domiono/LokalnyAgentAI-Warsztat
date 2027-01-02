"""Synthetic actual ordinary compact Workshop UI. Explicit reviewed inputs, no model inference."""
import os,re,time,json,hashlib,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,OUT
from host_stream075 import Stream
from audit_glb import audit
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and os.getenv('ANDROID_SERIAL')=='emulator-5554' and adb('get-serialno').strip()==b'emulator-5554'
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DOC='com.google.android.documentsui';NAME='Bob-axial079-test.glb'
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
 assert not all_glb();click('Zapisz GLB…');i=wait_for(lambda r:find(r,'Bob-model-3D.glb','android.widget.EditText',DOC),timeout=25);tap(fresh(i,'Bob-model-3D.glb','android.widget.EditText',DOC));focused=wait_for(lambda r:find(r,'Bob-model-3D.glb','android.widget.EditText',DOC),timeout=10);assert focused.get('focused')=='true';adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',NAME);wait_for(lambda r:find(r,NAME,'android.widget.EditText',DOC),timeout=20)
 def save_button(r):
  hits=[q for q in r.iter('node') if q.get('package')==DOC and q.get('class')=='android.widget.Button' and q.get('text','').upper() in ('SAVE','ZAPISZ') and q.get('enabled')=='true' and visible(q)];return hits[0] if len(hits)==1 else None
 old=wait_for(save_button,timeout=20);r=snap();new=save_button(r);assert new is not None and new.get('bounds')==old.get('bounds') and find(r,NAME,'android.widget.EditText',DOC) is not None;assert not all_glb();(OUT/'axis-picker.xml').write_text(ET.tostring(r,encoding='unicode'));r2=snap();same=save_button(r2);assert same is not None and same.get('bounds')==new.get('bounds') and find(r2,NAME,'android.widget.EditText',DOC) is not None;tap(same);locate('Zapisano GLB i sprawdzono dokładne bajty.');state=snap();assert find(state,'Zapisz GLB…') is None and find(state,'Zweryfikowana geometria modelu 3D','android.widget.ImageView') is None;capture('axis-saved');p=all_glb();assert len(p)==1 and p[0].endswith('/'+NAME);raw=adb('exec-out','cat',p[0]);assert len(raw)<500000;proof=audit(raw,FIXTURE,True);(OUT/'axis-saved.glb').write_bytes(raw);(OUT/'axis-glb-audit.json').write_text(json.dumps(proof,indent=2,sort_keys=True));return p[0],raw

def field_text(label):
 return locate(label,'android.widget.EditText').get('text')
def check_dims(axis,blank=False,diameter=None,length=None):
 a='Średnica poprzeczna walca (cm)';b='Długość walca wzdłuż '+axis.upper()+' (cm)'
 assert field_text(a)==('' if blank else str(diameter)) and field_text(b)==('' if blank else str(length))
 if blank:
  depth=locate('Głębokość prostopadłościanu (cm)','android.widget.EditText');assert depth.get('enabled')=='false' and depth.get('text')==''
def hole(part):
 x=part['holes'][0];axis=x['axis'];u,v={'x':'YZ','y':'XZ'}[axis]
 click('Dodaj otwór przelotowy');picker=locate('Kierunek otworu','android.widget.Spinner');assert picker.get('enabled')=='false' and any(a.get('text')==axis.upper()+' (bokiem)' for a in picker.iter('node'))
 pick('Kształt otworu','Prostokątny' if x['shape']=='box' else 'Okrągły');labels=['Średnica / wymiar otworu '+u+' (cm)','Wymiar prostokątnego otworu '+v+' (cm)','Środek otworu '+u+' względem części (cm)','Środek otworu '+v+' względem części (cm)']
 for i,(l,vv) in enumerate(zip(labels,x['size']+x['uv'])):
  if i==1 and x['shape']=='circle':continue
  enter(l,vv)
 locate('Kierunek otworu','android.widget.Spinner');capture('axis-y-hole-locked');click('Potwierdź otwór')
def part(q):
 click('Dodaj prostą część');enter('Krótka nazwa części (bez spacji)',q['id']);axis=q.get('axis','z')
 if q['shape']=='circle':
  pick('Kształt części','Walec okrągły')
  if axis!='z':pick('Kierunek walca',axis.upper()+' (bokiem)');check_dims(axis,True)
  a='xyz'.index(axis);diam=q['dimensions'][next(k for k in range(3) if k!=a)]
  enter('Średnica poprzeczna walca (cm)' if axis!='z' else 'Szerokość / średnica (cm)',diam)
  enter('Długość walca wzdłuż '+axis.upper()+' (cm)' if axis!='z' else 'Wysokość (cm)',q['dimensions'][a])
 else:
  assert locate('Kierunek walca','android.widget.Spinner').get('enabled')=='false'
  for l,v in zip(['Szerokość / średnica (cm)','Głębokość prostopadłościanu (cm)','Wysokość (cm)'],q['dimensions']):enter(l,v)
 for name,vals in [('Środek części',q['center']),('Punkt obrotu względem części',q['pivot'])]:
  for axis,v in zip('XYZ',vals):enter(name+' '+axis+' (cm)',v)
 for name,v in zip(['Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'],q['material']):enter(name+' (0–100%)',v)
 if q['holes']:hole(q)
 click('Potwierdź część')
def contact(a,b,z):
 click('Dodaj styk części');pick('Kierunek styku',{'x':'Bokami wzdłuż X','y':'Bokami wzdłuż Y','z':'Poziomo (Z, od dołu do góry)'}[z]);pick('Pierwsza część',a);pick('Druga część',b);click('Potwierdź styk')
def main(stream):
 adb('shell','wm','size','1080x2400');adb('shell','wm','density','240')
 p=stream.begin('default_off_and_cancel');adb('shell','am','start','-W','-n',ACT);assert not all_glb();menu();locate('Włączyć lokalny warsztat 3D?');capture('axis-default-off');click('Włącz');click('Proste części — bez pól technicznych');locate('Sprawdź dokładny plan');click('Anuluj');stream.end(p)
 p=stream.begin('typed_axis_change_contact_hold');menu();click('Proste części — bez pól technicznych')
 for q in FIXTURE['spec']['parts']:part(q)
 contact('round_y','support','y');contact('support','upright','z')
 # Cancelling an axis edit leaves already confirmed typed values and both contacts.
 click('Zmień część round_y');check_dims('y',diameter=18,length=20);pick('Kierunek walca','X (bokiem)');check_dims('x',True);capture('axis-x-blank');click('Anuluj')
 locate('round_y → support (styk boczny Y)');locate('support → upright (styk poziomy)')
 click('Zmień część round_y');check_dims('y',diameter=18,length=20);click('Zmień otwór 1');picker=locate('Kierunek otworu','android.widget.Spinner');assert picker.get('enabled')=='false' and any(n.get('text')=='Y (bokiem)' for n in picker.iter('node'));assert [field_text(k) for k in ['Średnica / wymiar otworu X (cm)','Wymiar prostokątnego otworu Z (cm)','Środek otworu X względem części (cm)','Środek otworu Z względem części (cm)']]==['4','6','-3','-1'];locate('Kierunek otworu','android.widget.Spinner');capture('axis-y-reopened');click('Anuluj')
 pick('Kierunek walca','X (bokiem)');check_dims('x',True);enter('Średnica poprzeczna walca (cm)',16);enter('Długość walca wzdłuż X (cm)',24);pick('Kierunek walca','Y (bokiem)');check_dims('y',True);capture('axis-y-blank');locate('Dodaj otwór przelotowy');assert find(snap(),'Zmień otwór 1') is None
 enter('Średnica poprzeczna walca (cm)',18);enter('Długość walca wzdłuż Y (cm)',20);hole(FIXTURE['spec']['parts'][0]);click('Potwierdź część')
 locate('support → upright (styk poziomy)');locate('Usuń styk 1');state=snap();assert find(state,'round_y → support (styk boczny Y)') is None and find(state,'Usuń styk 2') is None;capture('axis-contact-retained')
 # Re-review is mandatory; an intentionally impossible side contact holds without a worker.
 contact('round_y','support','x');click('Sprawdź dokładny plan');locate('Nie potwierdziłem zestawu. Sprawdź wymiary, otwory oraz styki; części nie mogą się nakładać. Niczego nie uruchomiono.');capture('axis-gap-held');assert not all_glb();click('Usuń styk 2');contact('round_y','support','y');click('Sprawdź dokładny plan');locate('Uruchomić lokalny zestaw części?');capture('axis-reviewed');assert not all_glb();stream.end(p)
 p=stream.begin('explicit_initial_preview');click('Uruchom lokalnie');locate('Zweryfikowana geometria modelu 3D','android.widget.ImageView');capture('axis-initial-preview');assert not all_glb();stream.end(p,verified=3)
 p=stream.begin('explicit_material_pivot_revision');click('Zmień część');locate('Sprawdź zmianę części');pick('Część do zmiany','round_y')
 for label,v in zip(['Nowy czerwony','Nowy zielony','Nowy niebieski','Nowa metaliczność','Nowa szorstkość'],FIXTURE['revision']['material']):enter(label+' (0–100%)',v)
 for axis,v in zip('XYZ',FIXTURE['revision']['pivot']):enter('Nowy punkt obrotu '+axis+' (cm)',v)
 click('Sprawdź zmianę części');locate('Uruchomić lokalny zestaw części?');capture('axis-revision-reviewed');assert not all_glb();stream.end(p)
 p=stream.begin('explicit_changed_only_preview_save');click('Uruchom lokalnie');locate('Zweryfikowana geometria modelu 3D','android.widget.ImageView');capture('axis-revised-preview');path,raw=save();stream.end(p,verified=1)
 p=stream.begin('restart_disable_preserve_exact_export');adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);locate('Narzędzia i ustawienia');assert find(snap(),'Zweryfikowana geometria modelu 3D','android.widget.ImageView') is None;menu();click('Wyłącz test');menu();locate('Włączyć lokalny warsztat 3D?');capture('axis-disabled');click('Nie');assert all_glb()==[path] and adb('exec-out','cat',path)==raw;stream.end(p);stream.finish();print('PASS_NATIVE_AXIAL079 actual reviewed round Y + Z, visible X/Y changes, 3+1 workers, exact GLB and restart',flush=True)

adb('logcat','-c');stream=Stream(adb,OUT/'axis-host-stream.json')
try:main(stream)
except BaseException:
 try:capture('axis-first-failure')
 except Exception:pass
 raise
finally:stream.close()
