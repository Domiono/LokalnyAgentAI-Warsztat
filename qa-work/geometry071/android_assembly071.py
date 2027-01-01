"""Proposed actual disposable Bob emulator assembly/revision visual form and SAF gate."""
import json,os,re,shlex,time,hashlib,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,node,tap,OUT
from geometry_ui_cases070 import CASES
from geometry_ui_verify070 import verify
assert os.getenv('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
PKG='pl.localagent.ai.bob';ACT=PKG+'/pl.localagent.ai.MainActivity';DATA='/sdcard/Documents/BobAssemblyQA'
def tree():return ET.fromstring(dump())
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def matches(n,label,kind=None):
 return visible(n) and (kind is None or n.get('class')==kind) and (n.get('content-desc')==label or n.get('text','').casefold()==label.casefold())
def find(r,label,kind=None,part=None):
 if part:
  # Select only a row proven by its direct child label, never guess which repeated field.
  rows=[q for q in r.iter('node') if any(x.get('text')==part for x in q.findall('node'))]
  rows=[q for q in rows if any(matches(x,label,kind) for x in q.iter('node'))]
  if len(rows)!=1:return None
  r=rows[0]
 found=[q for q in r.iter('node') if matches(q,label,kind)]
 if len(found)==1:return found[0]
 return None
def locate(label,kind=None,part=None,scroll=False):
 def check():return find(tree(),label,kind,part)
 n=check()
 if n is not None:return n
 if scroll:
  for direction in (-1,1):
   for j in range(18):
    r=tree();boxes=[x for x in r.iter('node') if x.get('class')=='android.widget.ScrollView' and visible(x)]
    if not boxes:break
    b=max(boxes,key=lambda n:bounds(n)[3]-bounds(n)[1]);x,y,x2,y2=bounds(b);m=(x+x2)//2;a=int(y+(y2-y)*.2);c=int(y+(y2-y)*.8)
    adb('shell','input','swipe',str(m),str(c if direction==1 else a),str(m),str(a if direction==1 else c),'350');time.sleep(.4)
    n=check()
    if n is not None:return n
 return wait_for(lambda r:find(r,label,kind,part),timeout=20)
def button(label,scroll=False):return locate(label,'android.widget.Button',scroll=scroll)
def enter(label,value,part=None):
 kind='android.widget.EditText';n=locate(label,kind,part,True);assert n.get('enabled')=='true'
 if n.get('text')==str(value):return
 tap(n);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 adb('shell','input','text',shlex.quote(str(value)));time.sleep(.3)
 # Close keyboard first then confirm exact row/field actually changed.
 adb('shell','input','keyevent','4');time.sleep(.4)
 assert locate(label,kind,part,True).get('text')==str(value),(label,value)
def pick(label,choice,part=None):
 kind='android.widget.Spinner';n=locate(label,kind,part,True)
 tap(n);tap(wait_for(lambda r:next((q for q in r.iter('node') if q.get('text')==choice and visible(q)),None)))
 n=locate(label,kind,part,True);assert any(x.get('text')==choice for x in n.iter('node')),(label,choice)
# Read-only probe of disposable QA app by direct run-as test commands.
# No quoted compound remote shell command. Only status 0/1 with no diagnostic
# proves a Boolean file predicate; all other responses fail closed.
PREF_PATH='shared_prefs/private_agent.xml'
PREF_ABSENT=b'BOB_QA_PREFS_ABSENT'
def diagnostic(label,raw):
 # Synthetic QA only; no full preferences payload or arbitrary credentials.
 print(label, 'bytes='+str(len(raw)), 'sha256='+hashlib.sha256(raw).hexdigest(),
       'prefix_hex='+raw[:16].hex(),flush=True)
def probe_result(r):
 if r.returncode not in (0,1) or r.stdout!=b'' or r.stderr!=b'':
  diagnostic('run-as test stdout',r.stdout);diagnostic('run-as test stderr',r.stderr)
  raise AssertionError('run-as test not a confirmed Boolean; status='+str(r.returncode))
 return r.returncode==0
def probe(flag,path):
 assert flag in ('-e','-L','-d','-r','-x','-f') and path in ('.','shared_prefs',PREF_PATH)
 r=subprocess.run(['adb','shell','run-as',PKG,'test',flag,path],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40)
 return probe_result(r)
def decode_prefs(raw,allow_absent=False):
 if raw==PREF_ABSENT:
  assert allow_absent,'preferences unexpectedly absent after persisted choice'
  return [],None
 try:
  root=ET.fromstring(raw);assert root.tag=='map'
  for key in ('chat_history','local_geometry_pilot_opt_in070'):assert len(root.findall("*[@name='"+key+"']"))<=1
  h=root.find("string[@name='chat_history']")
  data=[] if h is None else json.loads(h.text);assert isinstance(data,list)
 except (ET.ParseError,AssertionError,ValueError,TypeError):
  diagnostic('malformed synthetic prefs',raw);raise
 return data,root
def prefs(allow_absent=False):
 uid=adb('exec-out','run-as',PKG,'id','-u').strip()
 assert uid.isdigit() and int(uid)>=10000,'run-as debug app identity required'
 assert probe('-d','.') and not probe('-f','.') and probe('-r','.') and probe('-x','.'),'debug app private directory/Boolean probe unconfirmed'
 if probe('-e','shared_prefs') or probe('-L','shared_prefs'):
  assert probe('-d','shared_prefs') and not probe('-L','shared_prefs') and probe('-r','shared_prefs') and probe('-x','shared_prefs'),'invalid prefs directory'
 if not probe('-e',PREF_PATH) and not probe('-L',PREF_PATH):
  return decode_prefs(PREF_ABSENT,allow_absent)
 assert probe('-f',PREF_PATH) and not probe('-L',PREF_PATH) and probe('-r',PREF_PATH),'prefs not regular readable file'
 r=subprocess.run(['adb','exec-out','run-as',PKG,'cat',PREF_PATH],stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=40)
 if r.returncode!=0 or r.stderr:
  diagnostic('run-as cat stdout',r.stdout);diagnostic('run-as cat stderr',r.stderr)
  raise AssertionError('prefs read failed')
 # Sentinel can only originate from the verified missing-file branch above;
 # a file containing these bytes is malformed, never absence.
 assert r.stdout!=PREF_ABSENT
 return decode_prefs(r.stdout,False)
def menu():
 tap(node('Narzędzia i ustawienia'));tap(node('Warsztat 3D lokalnie (test)'))
def names():return set(adb('shell','find','/sdcard/Download','/sdcard/Documents','-name','Bob-assembly-qa*.glb').decode().splitlines())
def save(name):
 tap(button('Zapisz GLB…'));f=wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None))
 tap(f);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',name)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and n.get('text')==name),None))
 tap(wait_for(lambda r:next((n for n in r.iter('node') if n.get('text','').upper() in ('SAVE','ZAPISZ') and n.get('enabled')=='true'),None)))
 node('Zapisano GLB i sprawdzono dokładne bajty.');capture('saved-'+name)
 paths=[p for p in names() if p.endswith('/'+name)];assert len(paths)==1,paths
 return adb('exec-out','cat',paths[0])
# Exact JVM proven fresh source; actual native ARM/emulator runtime may differ in bytes only if
# independently verified and reviewed before counting. Current gate intentionally requires golden exact SHA.
ORIG='27711d6d40dfb60d649466b9120092ba6edcaa152d951e842393a8459d4068ee'
REV='b288154ac92e479bc352dc4ab3698328be264870b0ab52f40e709258fc985e33'
def fill_coords(label,values):
 for axis,v in zip('XYZ',values):enter(label+' '+axis+' (cm)',v)
def fill_component(name,origin,pivot,cap=False):
 enter('Nazwa części (a–z, cyfry, _)',name)
 fill_coords('Położenie części',origin);fill_coords('Punkt obrotu części',pivot)
 tap(button('Ustaw i dodaj część',True));node('Model 3D – lokalny warsztat (test)')
 for axis,v in zip('ABC',[22,16,12] if cap else [30,22,4]):enter('Wymiar '+axis+' (cm)',v,'Bryła początkowa')
 if cap:
  tap(button('Dodaj kolejną bryłę',True));pick('Działanie','Wytnij z modelu','Kolejna bryła');pick('Kształt','Walec / stożek','Kolejna bryła')
  for axis,v in zip('ABC',[16,4,4]):enter('Wymiar '+axis+' (cm)',v,'Kolejna bryła')
 for label,value in zip(('Czerwony','Zielony','Niebieski','Metaliczność','Szorstkość'),(60,65,70,80,25) if cap else (17,31,52,10,70)):enter(label+' (0–100%)',value)
 fill_coords('Najniższy punkt',[-11,-8,-6] if cap else [-15,-11,-2]);fill_coords('Najwyższy punkt',[11,8,6] if cap else [15,11,2]);enter('Liczba otworów przelotowych',1 if cap else 0)
 fill_coords('Początek pionowej kontroli',[0,0,20])
 pick('Co ma być pod punktem?','Wolny przelot' if cap else 'Pierwsza powierzchnia')
 if not cap:enter('Oczekiwana odległość do powierzchni (cm)',18)
 tap(button('Sprawdź plan'));node('Zestaw edytowalnych części (test)');locate(name+' · osobna część',scroll=True)
def prepare(wrong=False):
 menu();tap(locate('Zestaw edytowalnych części (test)'));node('Zestaw edytowalnych części (test)')
 fill_component('pedestal',[0,0,2],[0,0,-2]);fill_component('bored_cap',[0,0,10],[0,0,-6],True)
 tap(button('Dodaj styk',True));pick('Dolna część','pedestal');pick('Górna część','bored_cap')
 for i,point in enumerate(([0,0,4] if wrong else [-8,0,4],[8,0,4],[0,6,4]),1):fill_coords('Punkt '+str(i),point)
 tap(button('Sprawdź zestaw części'));node('Uruchomić lokalny zestaw części?');capture('assembly-reviewed')
def compute():
 tap(button('Uruchom lokalnie'));wait_for(lambda r:find(r,'Zweryfikowany model 3D'),timeout=95);node('Zweryfikowana geometria modelu 3D');capture('assembly-preview')
def revision():
 tap(button('Zmień część'));node('Zmień jedną część');pick('Część do zmiany','bored_cap')
 for lab,v in zip(('Nowy czerwony','Nowy zielony','Nowy niebieski','Nowa metaliczność','Nowa szorstkość'),(90,40,20,0,50)):enter(lab+' (0–100%)',v)
 fill_coords('Nowy punkt obrotu',[1,1,0]);tap(button('Sprawdź zmianę części'));node('Uruchomić lokalny zestaw części?');capture('revision-reviewed');compute()
def audit(raw,expected,filename):
 assert hashlib.sha256(raw).hexdigest()==expected,(filename,hashlib.sha256(raw).hexdigest())
 assert raw[:4]==b'glTF';(OUT/filename).write_bytes(raw)
 from scene_render066 import scene
 import struct
 tri,metrics,_=scene(raw);assert len(tri)==284
 assert all(abs(a-b)<2e-6 for a,b in zip(metrics['lo']+metrics['hi'],[-.15,0,-.11,.15,.16,.11]))
 n=struct.unpack_from('<I',raw,12)[0];doc=json.loads(raw[20:20+n]);assert [q['name'] for q in doc['nodes']]==['pedestal','bored_cap']
 target=doc['nodes'][1];pivot=[.01,.10,-.01] if expected==REV else [0,.04,0];assert all(abs(a-b)<2e-6 for a,b in zip(target['translation'],pivot))
 material=doc['materials'][1]['pbrMetallicRoughness'];color=[.9,.4,.2] if expected==REV else [.6,.65,.7]
 assert all(abs(a-b)<2e-6 for a,b in zip(material['baseColorFactor'][:3],color))
 proof={'file':filename,'sha256':expected,'bytes':len(raw),'triangles':len(tri),'bounds':metrics['lo']+metrics['hi'],'node_names':[q['name'] for q in doc['nodes']],'cap_pivot':target['translation'],'cap_material':material}
 (OUT/(filename+'.json')).write_text(json.dumps(proof,sort_keys=True));print('Exact assembly GLB',json.dumps(proof,sort_keys=True),flush=True)
adb('shell','mkdir','-p',DATA);f=OUT/'original.txt';f.write_bytes(b'untouched');adb('push',str(f),DATA+'/original.txt')
adb('shell','wm','size','1080x2400');adb('shell','wm','density','240');adb('shell','am','start','-W','-n',ACT);node('Narzędzia i ustawienia')
before,initial=prefs(allow_absent=True);flag=None if initial is None else initial.find("boolean[@name='local_geometry_pilot_opt_in070']")
assert flag is None or flag.get('value')=='false'
menu();node('Włączyć lokalny warsztat 3D?');capture('assembly-default-off');tap(button('Włącz'));node('Nowy model')
tap(locate('Zestaw edytowalnych części (test)'));node('Zestaw edytowalnych części (test)');tap(button('Anuluj'));assert not names()
prepare(True);tap(button('Uruchom lokalnie'));wait_for(lambda r:find(r,'Model niezatwierdzony lub nieaktualny. Niczego nie zapisano.'),timeout=95);assert not names()
prepare();compute();tap(button('Zapisz GLB…'));wait_for(lambda r:next((n for n in r.iter('node') if n.get('class')=='android.widget.EditText' and visible(n)),None));adb('shell','input','keyevent','4');time.sleep(2);assert not names()
prepare();compute();audit(save('Bob-assembly-qa1.glb'),ORIG,'bored_pedestal.glb');assert len(names())==1
prepare();compute();revision();audit(save('Bob-assembly-qa2.glb'),REV,'bored_pedestal_revision.glb');saved=names();assert len(saved)==2
adb('shell','am','force-stop',PKG);adb('shell','am','start','-W','-n',ACT);node('Narzędzia i ustawienia')
assert prefs()[0]==before and names()==saved and adb('exec-out','cat',DATA+'/original.txt')==b'untouched'
menu();tap(locate('Wyłącz test'));assert prefs()[1].find("boolean[@name='local_geometry_pilot_opt_in070']").get('value')=='false'
log=adb('logcat','-d','-s','BobGeometry070','chromium','AndroidRuntime').decode('utf-8','replace')
(OUT/'assembly-native.log').write_text(log[-40000:],encoding='utf-8');assert 'FATAL EXCEPTION' not in log
print('PASS ASSEMBLY071 ANDROID actual visual components, wrong contact held, canceled SAF no file, original and revised exact verified GLB, restart/default-off disable, source/history unchanged',flush=True)
